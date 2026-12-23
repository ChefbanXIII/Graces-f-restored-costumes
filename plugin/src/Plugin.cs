using System;
using System.Threading;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using BepInEx;
using BepInEx.Logging;
using CriWare;
using HarmonyLib;
using UnityEngine;
using UnityEngine.AddressableAssets;
using UnityEngine.AddressableAssets.ResourceLocators;
using UnityEngine.ResourceManagement.ResourceLocations;
using UnityEngine.ResourceManagement.ResourceProviders;

namespace RestoredCostumes
{
    // Adds costumes in empty DLC slots. It never grants a paid Steam DLC:
    // only the slots added by this plugin are declared.
    [BepInPlugin("local.tog.restoredcostumes", "Restored Costumes", "1.3.0")]
    public class Plugin : BaseUnityPlugin
    {
        class Slot { public int Number, Order; public string Folder; }
        class Asset { public bool Model; public string Id, CloneOf, File, Guid; }

        static ManualLogSource L;
        static readonly List<Slot> Slots = new List<Slot>();
        static readonly List<List<Asset>> Packs = new List<List<Asset>>();
        static readonly List<KeyValuePair<string, string>> Redirects = new List<KeyValuePair<string, string>>();
        static CriAtomExWaveVoicePool WavePool;
        static readonly Dictionary<string, Track> Music = new Dictionary<string, Track>();
        static readonly HashSet<CriAtomExPlayer> Used = new HashSet<CriAtomExPlayer>();
        static bool registered, busy;

        const int TableRva = 0x5075E0, TableLen = 118;
        // Expected start of the table: if the game was updated, nothing is touched.
        static readonly int[] Expect = { -1, 12, 13, 14, 15, 16, 18, 19 };

        [DllImport("kernel32", CharSet = CharSet.Unicode, SetLastError = true)] static extern IntPtr LoadLibraryW(string p);
        [DllImport("kernel32", SetLastError = true)] static extern bool VirtualProtect(IntPtr a, UIntPtr n, uint p, out uint old);

        void Awake()
        {
            L = Logger;
            try
            {
                string root = Path.Combine(Path.GetDirectoryName(Info.Location), "costumes");
                foreach (string dir in Directory.GetDirectories(root)) if (!dir.EndsWith(".tmp") && File.Exists(Path.Combine(dir, "costume.txt"))) ReadPack(dir);
                if (!PatchTable()) return;
                var h = new Harmony("local.tog.restoredcostumes");
                var t = typeof(Noble.AddContentsManagerWindows);
                h.Patch(AccessTools.Method(t, "GetEntitlementData"), postfix: new HarmonyMethod(typeof(Plugin), nameof(AfterEntitlement)));
                h.Patch(AccessTools.Method(t, "GetAddContenstPath"), prefix: new HarmonyMethod(typeof(Plugin), nameof(BeforePath)));
                h.Patch(AccessTools.Method(typeof(Noble.AssetManager), "ExistAddress"), prefix: new HarmonyMethod(typeof(Plugin), nameof(BeforeExist)));
                h.Patch(AccessTools.Method(typeof(Noble.ObjectManager), "CreateObject"), prefix: new HarmonyMethod(typeof(Plugin), nameof(BeforeCreate)), postfix: new HarmonyMethod(typeof(Plugin), nameof(AfterCreate)));
                var alt = AccessTools.TypeByName("DisableAltEnter");
                h.Patch(AccessTools.Method(alt, "Start"), postfix: new HarmonyMethod(typeof(Plugin), nameof(AfterAltStart)));
                h.Patch(AccessTools.Method(alt, "OnDestroy"), prefix: new HarmonyMethod(typeof(Plugin), nameof(BeforeAltDestroy)));
                try
                {
                    h.Patch(AccessTools.Method(typeof(CriAtomExPlayer), "SetCue", new[] { typeof(CriAtomExAcb), typeof(string) }), prefix: new HarmonyMethod(typeof(Plugin), nameof(BeforeCue)));
                    h.Patch(AccessTools.Method(typeof(CriAtomExAcb), "GetWaveFormInfo", new[] { typeof(string), typeof(CriAtomEx.WaveformInfo).MakeByRefType() }), prefix: new HarmonyMethod(typeof(Plugin), nameof(BeforeWave)));
                }
                catch (Exception e) { Music.Clear(); L.LogError("Music disabled: " + e); }
                try
                {
                    h.Patch(AccessTools.Method(typeof(Noble.SoundManager), "PlaySound"), postfix: new HarmonyMethod(typeof(Plugin), nameof(AfterPlaySound)));
                    h.Patch(AccessTools.Method(typeof(Noble.SoundManager), "GetMessageId"), postfix: new HarmonyMethod(typeof(Plugin), nameof(AfterMessageId)));
                }
                catch (Exception e) { Subtitles.Native = 0; L.LogError("Subtitles disabled: " + e.Message); }
                try { h.Patch(AccessTools.Method(typeof(Noble.SoundManager), "GetSequencePosition"), postfix: new HarmonyMethod(typeof(Plugin), nameof(AfterPosition))); }
                catch (Exception e) { L.LogError("Song position unavailable: " + e.Message); }
                L.LogInfo("Ready: " + Slots.Count + " slot(s), " + Packs.Count + " pack(s).");
            }
            catch (Exception e) { L.LogError(e); }
        }

        static void ReadPack(string dir)
        {
            var assets = new List<Asset>();
            foreach (string raw in File.ReadAllLines(Path.Combine(dir, "costume.txt")))
            {
                string[] p = raw.Trim().Split('|');
                if (p[0] == "slot") Slots.Add(new Slot { Number = int.Parse(p[1]), Order = int.Parse(p[2]), Folder = dir.Replace('\\', '/') });
                else if (p[0] == "file") Redirects.Add(new KeyValuePair<string, string>(p[1], Path.Combine(dir, p[2]).Replace('\\', '/')));
                else if (p[0] == "music")
                    Music[p[1]] = new Track { File = Path.Combine(dir, p[2]).Replace('\\', '/'), Samples = long.Parse(p[3]), Gain = p.Length > 4 ? double.Parse(p[4], System.Globalization.CultureInfo.InvariantCulture) : 0.45 };
                else if (p[0] == "texture" || p[0] == "model")
                    assets.Add(new Asset { Model = p[0] == "model", Id = p[1], CloneOf = p[2], File = Path.Combine(dir, p[3]).Replace('\\', '/'), Guid = p[4] });
            }
            Packs.Add(assets);
        }

        // PS3 DLC music missing from the remaster: play the supplied file instead of a game cue.
        static bool BeforeCue(CriAtomExPlayer __instance, string __1)
        {
            Track t;
            if (__1 == null || !Music.TryGetValue(__1, out t))
            {
                if (Used.Remove(__instance)) __instance.UnsetCategory(); // player handed back to the game
                return true;
            }
            // Never hand ADX to this player: the game runs with a decryption key that CRI also applies to plain ADX,
            // which comes out as extremely loud noise. PCM (WAVE) is played untouched.
            try
            {
                if (WavePool == null) WavePool = new CriAtomExWaveVoicePool(4, 2, 48000, false, 0);
                t.Load();
            }
            catch (Exception e) { L.LogError("Music unavailable: " + e.Message); return true; }
            __instance.SetData(t.Data, t.Size);
            __instance.SetFormat(CriAtomEx.Format.WAVE);
            __instance.SetNumChannels(2);
            __instance.SetSamplingRate(48000);
            __instance.SetCategory("BGM"); // follows the music volume setting
            Used.Add(__instance);
            L.LogInfo("Added music: " + __1);
            string group = __1.Substring(0, __1.LastIndexOf('_') + 1); // get the other tracks of this costume ready
            foreach (var m in Music)
                if (m.Value != t && m.Key.StartsWith(group)) { Track o = m.Value; ThreadPool.QueueUserWorkItem(_ => { try { o.Load(); } catch { } }); }
            return false;
        }

        static bool BeforeWave(string __0, ref CriAtomEx.WaveformInfo __1, ref bool __result)
        {
            Track t;
            if (__0 == null || !Music.TryGetValue(__0, out t)) return true;
            __1 = new CriAtomEx.WaveformInfo { samplingRate = 48000, numChannels = 2, numSamples = t.Samples, streamingFlag = true };
            __result = true; return false;
        }

        // The playlist is filled when the game reads its DLC, which can happen again: checked before each sound.
        static bool playlistOff; static long native0;
        static void AddToPlaylist()
        {
            if (playlistOff || Music.Count == 0) return;
            try { int n = Playlist.Tick(native0, Music.ContainsKey, SingletonLanguage()); if (n > 0) L.LogInfo("Battle Music Playlist: " + n + " song(s) added"); }
            catch (Exception e) { playlistOff = true; L.LogError(e); }
        }

        // Subtitles of the costume victory scenes
        static void AfterPlaySound(string __2, uint __result)
        {
            AddToPlaylist();
            Track t;
            if (__2 != null && Music.TryGetValue(__2, out t)) { if (Playing.Count > 32) Playing.Clear(); Playing[__result] = t; }
            if (__2 == null || !__2.StartsWith("VB")) return;
            try { Subtitles.Voice(__2, __result, Time.unscaledTime); } catch (Exception e) { L.LogError(e); }
        }

        // Our songs have no CRI sequence: without this the game reads -1 and the music list shows 59:59.
        static readonly Dictionary<uint, Track> Playing = new Dictionary<uint, Track>();
        static void AfterPosition(uint __1, ref long __result)
        {
            Track t;
            if (__result >= 0 || !Playing.TryGetValue(__1, out t)) return;
            long ms = criAtomExPlayback_GetTime(__1);
            if (ms >= 0) __result = t.Position(ms);
        }
        [DllImport("cri_ware_unity")] static extern long criAtomExPlayback_GetTime(uint id);

        static void AfterMessageId(uint __0, ref long __result)
        {
            try { __result = Subtitles.Message(__0, __result, Time.unscaledTime, SingletonLanguage()); } catch (Exception e) { Subtitles.Native = 0; L.LogError(e); }
        }

        static string SingletonLanguage() { return Noble.UnityLanguageFunctions.GetTextLanguageString(); }

        static bool PatchTable()
        {
            IntPtr m = LoadLibraryW(Path.Combine(Application.dataPath, "Plugins/x86_64/GameNative.dll").Replace('/', '\\'));
            if (m == IntPtr.Zero) { L.LogError("GameNative.dll not found"); return false; }
            IntPtr table = new IntPtr(m.ToInt64() + TableRva);
            for (int i = 0; i < Expect.Length; i++)
                if (Marshal.ReadInt32(table, i * 4) != Expect[i]) { L.LogError("Unknown game version: plugin disabled."); return false; }
            foreach (Slot s in Slots)
                if (s.Number < 1 || s.Number >= TableLen || Marshal.ReadInt32(table, s.Number * 4) != -1) { L.LogError("Slot " + s.Number + " is not free: plugin disabled."); return false; }
            if (!HookPath(m)) return false;
            Subtitles.Native = native0 = m.ToInt64();
            uint old, dummy;
            if (!VirtualProtect(table, (UIntPtr)(TableLen * 4), 4, out old)) { L.LogError("VirtualProtect failed"); return false; }
            foreach (Slot s in Slots) Marshal.WriteInt32(table, s.Number * 4, s.Order);
            VirtualProtect(table, (UIntPtr)(TableLen * 4), old, out dummy);
            return true;
        }

        // The engine reads costumes from its archive (btl/acf/pccNNN.acf). For added costumes,
        // and only those, the read is redirected to the supplied file. Source: hook.c
        const int PathRva = 0x4710D0, AssignRva = 0x8AEA0;
        static readonly byte[] PathEntry = { 0x48, 0x89, 0x5C, 0x24, 0x10, 0x48, 0x89, 0x74, 0x24, 0x18 };
        const int HRedir = 24, RedirSize = 512, MaxRedir = 48, HRing = HRedir + RedirSize * MaxRedir;
        static readonly byte[] Handler = Convert.FromBase64String("QVdJictBVkFVQVRVSInNV1ZTSInTSIPsKEiDeRgPdgNIiylJi3sQSIP/AXYKgH0BOg+EjQEAAESLYwhIjVMYMfZMieBFheR0fA8fgAAAAABED74CRYTAdFoxwA8fRAAASInBSIPAAYA8AgB180g5+XNBRA++TD3/RY1pv0WNUSBBg/0aRQ9CykQPvhQKRTnKdSFED75MPftFjWm/RY1RIEGD/RpFD0LKRA++VAr8RTnKdC1Ig8YBSIHCAAIAAEk59HWNMcBIg8QoW15fXUFcQV1BXkFfw2YuDx+EAAAAAABJiflFMdJJKcFOjXQNAOsSTY1KAUw50XQoRQ++RBIBTYnKRw++DBZFjXm/RY1pIEGD/xpFD0LNRTnIdNRMOdB1konwSInyTIsLSMHgCUjB4gmAfAM4AEiNfBM4D4TbAAAASI0EEzH2SIPGAYB8MDgAdfVJifBIifpMidlB/9G4AQAAAPAPwUMMg+A/SMHgCEiNlAMYYAAAMcDGAgDGQgEA6whIPfkAAAB3GUiJwUiDwAFED7ZMB/9MjQQCRYgISDnwct9Ig8ECSAHRxgEA8EiDDCQAxgJSg0MQAbgBAAAA6QH///+4AQAAAPAPwUMMg+A/SMHgCEiNlAMYYAAAMcDGAgDGQgEA6whIPfkAAAB3GUmJwUiDwAFED7ZEBf9IjQwCRIgBSDn4ct9KjUQKAsYAAPBIgwwkAMYCQeueRTHASIn6TInZQf/RuAEAAADwD8FDDLkBAAAAg+A/SMHgCEiNlAMYYAAAxgIAxkIBAOlV////");
        static IntPtr ctx;
        static uint read;

        [DllImport("kernel32", SetLastError = true)] static extern IntPtr VirtualAlloc(IntPtr a, UIntPtr n, uint type, uint prot);
        [DllImport("kernel32")] static extern bool FlushInstructionCache(IntPtr proc, IntPtr a, UIntPtr n);
        [DllImport("kernel32")] static extern IntPtr GetCurrentProcess();

        static void Text(IntPtr at, string s, int max)
        {
            byte[] b = System.Text.Encoding.UTF8.GetBytes(s);
            if (b.Length >= max) throw new Exception("Path too long: " + s);
            Marshal.Copy(b, 0, at, b.Length); Marshal.WriteByte(at, b.Length, 0);
        }

        static bool HookPath(IntPtr m)
        {
            long f = m.ToInt64() + PathRva;
            for (int i = 0; i < PathEntry.Length; i++)
                if (Marshal.ReadByte(new IntPtr(f + i)) != PathEntry[i]) { L.LogError("Unknown path function: plugin disabled."); return false; }
            if (Redirects.Count > MaxRedir) { L.LogError("Too many costumes."); return false; }
            IntPtr cave = IntPtr.Zero;
            for (long a = (m.ToInt64() & ~0xFFFFL) - 0x10000; a > 0x10000 && m.ToInt64() - a < 0x70000000L && cave == IntPtr.Zero; a -= 0x10000)
                cave = VirtualAlloc(new IntPtr(a), (UIntPtr)4096, 0x3000, 0x40);
            ctx = VirtualAlloc(IntPtr.Zero, (UIntPtr)0x10000, 0x3000, 4); // zero-filled
            if (cave == IntPtr.Zero || ctx == IntPtr.Zero) { L.LogError("Out of memory: plugin disabled."); return false; }
            Marshal.WriteInt64(ctx, m.ToInt64() + AssignRva);
            Marshal.WriteInt32(ctx, 8, Redirects.Count);
            for (int i = 0; i < Redirects.Count; i++)
            {
                IntPtr r = new IntPtr(ctx.ToInt64() + HRedir + i * RedirSize);
                Text(r, Redirects[i].Key, 32); Text(new IntPtr(r.ToInt64() + 32), Redirects[i].Value, 480);
            }
            byte[] c = {
                0x48,0x83,0xEC,0x28, 0x48,0x89,0x4C,0x24,0x20, 0x48,0xBA,0,0,0,0,0,0,0,0, 0x48,0xB8,0,0,0,0,0,0,0,0,
                0xFF,0xD0, 0x48,0x8B,0x4C,0x24,0x20, 0x48,0x83,0xC4,0x28, 0x84,0xC0, 0x75,0x13,
                0x48,0x89,0x5C,0x24,0x10, 0xFF,0x25,0,0,0,0, 0,0,0,0,0,0,0,0, 0xB0,0x01,0xC3 };
            BitConverter.GetBytes(ctx.ToInt64()).CopyTo(c, 11);
            BitConverter.GetBytes(cave.ToInt64() + 0x100).CopyTo(c, 21);
            BitConverter.GetBytes(f + 5).CopyTo(c, 55);
            Marshal.Copy(c, 0, cave, c.Length);
            Marshal.Copy(Handler, 0, new IntPtr(cave.ToInt64() + 0x100), Handler.Length);
            uint old, dummy;
            if (!VirtualProtect(new IntPtr(f), (UIntPtr)5, 0x40, out old)) { L.LogError("VirtualProtect failed"); return false; }
            byte[] j = { 0xE9, 0, 0, 0, 0 };
            BitConverter.GetBytes((int)(cave.ToInt64() - (f + 5))).CopyTo(j, 1);
            Marshal.Copy(j, 0, new IntPtr(f), 5);
            VirtualProtect(new IntPtr(f), (UIntPtr)5, old, out dummy);
            FlushInstructionCache(GetCurrentProcess(), new IntPtr(f), (UIntPtr)5);
            return true;
        }

        static void Drain()
        {
            if (ctx == IntPtr.Zero) return;
            uint head = (uint)Marshal.ReadInt32(ctx, 12);
            if (head - read > 64) read = head - 64;
            for (; read != head; read++)
            {
                IntPtr e = new IntPtr(ctx.ToInt64() + HRing + (read & 63) * 256);
                byte t = Marshal.ReadByte(e);
                if (t == 0) return; // being written
                L.LogInfo((t == 'R' ? "Supplied file: " : "External path: ") + Marshal.PtrToStringAnsi(new IntPtr(e.ToInt64() + 1)));
            }
        }

        static void AfterEntitlement(List<int> ___contentIdList)
        {
            foreach (Slot s in Slots) if (s.Number >= 85 && s.Number <= 96 && !___contentIdList.Contains(s.Order)) ___contentIdList.Add(s.Order);
        }

        static bool BeforePath(int __0, ref string __result)
        {
            foreach (Slot s in Slots) if (s.Order == __0) { __result = s.Folder; L.LogInfo("Reading added DLC " + s.Number); return false; }
            return true;
        }

        static void BeforeExist()
        {
            if (registered || busy) return;
            busy = true;
            try { Register(); } catch (Exception e) { L.LogError(e); }
            registered = true; busy = false;
        }

        static bool Ours(string id) { foreach (var p in Packs) foreach (var a in p) if (a.Id == id || (a.Model && a.CloneOf == id)) return true; return false; }
        static void BeforeCreate(string __0) { if (Ours(__0)) L.LogInfo("Game requests model " + __0); }
        static void AfterCreate(string __0, int __result) { Drain(); if (Ours(__0)) L.LogInfo("Model " + __0 + " -> object " + __result); }

        // Fix for a game bug: on exit it only unhooks its window procedure when the window
        // is active; otherwise Windows calls code that was already freed (crash).
        static IntPtr window;
        static void AfterAltStart(IntPtr ___oldWndProc) { if (___oldWndProc != IntPtr.Zero) window = GetActiveWindow(); }
        static bool BeforeAltDestroy(IntPtr ___oldWndProc)
        {
            if (window == IntPtr.Zero || ___oldWndProc == IntPtr.Zero || !IsWindow(window)) return true;
            SetWindowLongPtrW(window, -4, ___oldWndProc); window = IntPtr.Zero; return false;
        }
        [DllImport("user32")] static extern IntPtr GetActiveWindow();
        [DllImport("user32")] static extern bool IsWindow(IntPtr w);
        [DllImport("user32")] static extern IntPtr SetWindowLongPtrW(IntPtr w, int i, IntPtr v);

        static IResourceLocation Find(string key, Type type)
        {
            var h = Addressables.LoadResourceLocationsAsync((object)key, type);
            var r = h.WaitForCompletion();
            var loc = r != null && r.Count > 0 ? r[0] : null;
            Addressables.Release(h);
            if (loc == null) throw new Exception("Original asset not found: " + key);
            return loc;
        }

        static IResourceLocation Bundle(IResourceLocation src, Asset a)
        {
            var o = src.Data as AssetBundleRequestOptions;
            var n = new AssetBundleRequestOptions { BundleName = "restored_" + a.Id, Hash = "", Crc = 0, BundleSize = new FileInfo(a.File).Length };
            if (o != null) { n.AssetLoadMode = o.AssetLoadMode; n.Timeout = o.Timeout; n.RetryCount = o.RetryCount; }
            return new ResourceLocationBase("restored_" + a.Id + ".bundle", a.File, src.ProviderId, src.ResourceType) { Data = n };
        }

        static bool IsBundleOf(IResourceLocation l, string id) { return l.InternalId.Replace('\\', '/').EndsWith("togf_model_assets_" + id + ".bundle"); }

        static void Register()
        {
            var map = new ResourceLocationMap("RestoredCostumes", 128);
            foreach (var pack in Packs)
            {
                var swap = new Dictionary<string, IResourceLocation>();
                foreach (Asset a in pack)
                {
                    Type type = a.Model ? typeof(GameObject) : typeof(Texture2D);
                    IResourceLocation src = Find(a.CloneOf, type);
                    var deps = new List<IResourceLocation>();
                    int hits = 0;
                    foreach (IResourceLocation d in src.Dependencies)
                    {
                        IResourceLocation use = d;
                        if (IsBundleOf(d, a.CloneOf)) { use = swap[a.CloneOf] = Bundle(d, a); hits++; }
                        else foreach (var kv in swap) if (IsBundleOf(d, kv.Key)) { use = kv.Value; hits++; }
                        deps.Add(use);
                    }
                    map.Add(a.Id, new ResourceLocationBase(a.Id, a.Guid, src.ProviderId, src.ResourceType, deps.ToArray()) { Data = src.Data });
                    if (a.Model) { L.LogInfo("Model " + a.Id + " : " + hits + "/" + deps.Count + " dependencies replaced"); swap.Clear(); } // each model follows its textures
                }
            }
            Addressables.AddResourceLocator(map);
            L.LogInfo("Costumes registered.");
        }
    }
}
