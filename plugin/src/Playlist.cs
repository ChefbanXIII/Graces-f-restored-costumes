using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;

/// <summary>
/// Adds the costume battle themes to the game's own Battle Music Playlist (Options), after the 18 games of the
/// Battle BGM Pack. Nothing is added when that pack is not installed: the playlist does not exist then.
/// </summary>
public static class Playlist
{
    // Native list: { vtable, int packs, int songs, Pack[24] }, Pack = { name, title[2], cue[2], int count }
    const int Manager = 0x904BD8, Rebuild = 0xED8B0, Stock = 18, PackSize = 0x30;
    // The "all songs" page has room for 41 lines and the stock list uses 36.
    static readonly string[][] Extra = // name, then cue|title pairs
    {
        new[] { ".hack//Link", "ADMUS_DH_HAS_B0|" + Texts.Normal, "ADMUS_DH_HAS_B1|Howling Death" },
        new[] { "Dearly Stars", "ADMUS_IM_ERI_B0|" + Texts.Precog, "ADMUS_IM_RYO_B0|Dazzling World" },
        new[] { "Dearly Stars (2)", "ADMUS_IM_AI__B0|ALIVE" },
    };

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] delegate void RebuildFn(IntPtr manager);
    static readonly Dictionary<string, IntPtr> Text = new Dictionary<string, IntPtr>();

    /// <summary>returns the number of songs added, 0 when there was nothing to do</summary>
    public static int Tick(long native, Func<string, bool> available, string language, bool rebuild = true)
    {
        if (native == 0) return 0;
        IntPtr m = Marshal.ReadIntPtr(new IntPtr(native + Manager));
        if (m == IntPtr.Zero || Marshal.ReadInt32(m, 8) != Stock || Marshal.ReadInt32(m, 12) != Stock * 2) return 0; // absent, or already done
        int n = Stock, added = 0;
        foreach (string[] e in Extra)
        {
            int at = 0x10 + n * PackSize, k = 0;
            for (int i = 1; i < e.Length; i++)
            {
                string[] p = e[i].Split(new[] { '|' }, 2);
                if (!available(p[0])) continue;
                Marshal.WriteIntPtr(m, at + 0x08 + 8 * k, Str(Texts.Pick(p[1], language))); Marshal.WriteIntPtr(m, at + 0x18 + 8 * k, Str(p[0])); k++;
            }
            if (k == 0) continue;
            if (k == 1) { Marshal.WriteIntPtr(m, at + 0x10, IntPtr.Zero); Marshal.WriteIntPtr(m, at + 0x20, IntPtr.Zero); }
            Marshal.WriteIntPtr(m, at, Str(e[0])); Marshal.WriteInt32(m, at + 0x28, k);
            n++; added += k;
        }
        if (added == 0) return 0;
        Marshal.WriteInt32(m, 12, Stock * 2 + added); Marshal.WriteInt32(m, 8, n);
        if (rebuild) ((RebuildFn)Marshal.GetDelegateForFunctionPointer(new IntPtr(native + Rebuild), typeof(RebuildFn)))(m); // apply the saved on/off choices
        return added;
    }

    static IntPtr Str(string s)
    {
        IntPtr p;
        if (Text.TryGetValue(s, out p)) return p;
        byte[] b = Encoding.UTF8.GetBytes(s + "\0"); p = Marshal.AllocHGlobal(b.Length); Marshal.Copy(b, 0, p, b.Length);
        return Text[s] = p; // kept: the game holds the address
    }
}
