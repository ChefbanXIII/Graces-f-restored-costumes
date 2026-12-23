using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;

/// <summary>
/// The costume victory scenes are still in the game (animation and voice) but their subtitles were removed.
/// The game shows the message whose number comes from the voice (SoundManager.GetMessageId). We answer that call for
/// these voices, after putting our own translated text in two entries of the message table: the game then draws it itself.
/// </summary>
public static class Subtitles
{
    struct Line
    {
        public float At; public int Face; public string Fr, En;
        public Line(double at, int face, string fr, string en) { At = (float)at; Face = face; Fr = fr; En = en; }
    }

    const int Asbel = 0x80, Sophie = 0x40, Cheria = 0x10, Malik = 0x08, Pascal = 0x04, Richard = 0x02;

    // key: voice VBV_<key>_01_01
    static readonly Dictionary<int, Line[]> Scenes = new Dictionary<int, Line[]>
    {
        { 68, new[] { new Line(0, Malik, "Tu es devenu fort.\nBien plus qu'à l'époque...", "You've grown strong.\nFar stronger than back then..."),
                      new Line(4.8, Asbel, "Je n'avais pas le choix...\nC'est grâce à vous, capitaine.", "I had no choice but to...\nIt's all thanks to you, Captain.") } },
        { 69, new[] { new Line(0, Richard, "J'aimerais vous inviter\nà une fête à Barona.", "I'd like to invite you all\nto a party in Barona."),
                      new Line(3.1, Cheria, "Hein ?! Nous ?", "Huh?! Us?"),
                      new Line(6.1, Sophie, "Moi aussi, je vais monter\nsur la scène qui brille ?", "Do I get to go up\non the sparkly stage too?"),
                      new Line(10.1, Pascal, "Alors, au travail !\nOn répète tous les quatre !", "Then let's get practicing,\nall four of us!"),
                      new Line(12.6, Sophie | Cheria, "Oui !", "Yeah!"),
                      new Line(14.0, Richard, "Attendez, laissez-moi\nd'abord vous expliquer !", "Wait, let me\nexplain first!") } },
        { 70, new[] { new Line(0, Asbel, "Moi, je suis Asbel Lhant.", "I am Asbel Lhant, after all.") } },
        { 71, new[] { new Line(0, Sophie, "Je l'ai trouvé... mon...", "I found it... my...") } },
        { 72, new[] { new Line(0, Cheria, "Il y a peu, j'étais encore\ncensée être fragile...", "Until recently, I was supposed\nto be the sickly one..."),
                      new Line(4.0, Richard, "Censée être fragile ?!", "Supposed to be?!") } },
        { 73, new[] { new Line(0, Pascal, "Tu sais, mon rêve à moi, c'est\nde devenir un chat sauvage, miaou !", "You know what? My dream is\nto become a wildcat, meow!") } },
        { 74, new[] { new Line(0, Sophie, "♪ ♪ ♪", "♪ ♪ ♪") } },
        { 75, new[] { new Line(0, Sophie, "♪ ♪ ♪", "♪ ♪ ♪") } },
        { 76, new[] { new Line(0, Richard, "Seuls ceux qui sont prêts à être vendus\nont le droit de vendre des gelées de pomme !", "Only those prepared to be sold\nhave the right to sell Apple Gels!") } },
    };

    // Two entries of the message table are borrowed in turn, so that the game sees a new number for each line.
    // The first is a test string the game never shows; the second is given back when the next voice plays.
    static readonly int[] Slot = { 3700000, 3726200 };
    static readonly IntPtr[] Old = new IntPtr[2], Mine = new IntPtr[2];
    static readonly int[] OldFace = new int[2];
    const int Table = 0x7CCFE8;

    public static long Native;
    static Line[] lines; static uint playback; static float start; static int shown; static bool group;

    /// <summary>a victory or battle voice starts</summary>
    public static void Voice(string label, uint id, float now)
    {
        Restore(); lines = null; group = false;
        int n;
        if (Native == 0 || !label.StartsWith("VBV_") || !label.EndsWith("_01_01") || !int.TryParse(label.Substring(4, 2), out n)) return;
        playback = id; start = now; shown = -1;
        group = n == 47; // "We are?!" in idol costumes: same words as the ordinary scene, already in the game
        Scenes.TryGetValue(n, out lines);
    }

    /// <summary>message number wanted by the game for this playback; original = what the voice file says</summary>
    public static long Message(uint id, long original, float now, string language)
    {
        if (id != playback || original == -1) return original;
        if (group)
        {
            long k = original % 100000000 - 3726400;
            return k >= 0 && k <= 5 ? 3711500 + k : original;
        }
        if (lines == null) return original;
        int i = 0; while (i + 1 < lines.Length && now - start >= lines[i + 1].At) i++;
        if (i != shown)
        {
            if (!Put(i % 2, lines[i].Face, language == "fr" ? lines[i].Fr : lines[i].En)) { lines = null; return original; }
            shown = i;
        }
        return Slot[i % 2];
    }

    static bool Put(int s, int face, string text)
    {
        IntPtr n = Find(Slot[s]);
        if (n == IntPtr.Zero) return false;
        IntPtr cur = Marshal.ReadIntPtr(n, 0x30);
        if (Mine[s] == IntPtr.Zero) Mine[s] = Marshal.AllocHGlobal(512);
        if (cur != Mine[s]) { Old[s] = cur; OldFace[s] = Marshal.ReadInt32(n, 0x28); }
        byte[] b = Encoding.UTF8.GetBytes(text + "\0");
        if (b.Length > 512) return false;
        Marshal.Copy(b, 0, Mine[s], b.Length);
        Marshal.WriteInt32(n, 0x28, (sbyte)face); // the game stores this byte sign-extended
        Marshal.WriteIntPtr(n, 0x30, Mine[s]);
        return true;
    }

    static void Restore()
    {
        for (int s = 0; s < 2; s++)
        {
            if (Old[s] == IntPtr.Zero) continue;
            IntPtr n = Find(Slot[s]); // looked up again: the table is rebuilt when the language changes
            if (n != IntPtr.Zero && Marshal.ReadIntPtr(n, 0x30) == Mine[s]) { Marshal.WriteInt32(n, 0x28, OldFace[s]); Marshal.WriteIntPtr(n, 0x30, Old[s]); }
            Old[s] = IntPtr.Zero;
        }
    }

    // std::map<int64, { int face; char* text }>
    static IntPtr Find(long key)
    {
        IntPtr head = Marshal.ReadIntPtr(new IntPtr(Native + Table));
        if (head == IntPtr.Zero) return IntPtr.Zero;
        IntPtr n = Marshal.ReadIntPtr(head, 8), best = head;
        for (int guard = 0; guard < 64 && Marshal.ReadByte(n, 0x19) == 0; guard++)
            if (Marshal.ReadInt64(n, 0x20) >= key) { best = n; n = Marshal.ReadIntPtr(n); } else n = Marshal.ReadIntPtr(n, 0x10);
        return best != head && Marshal.ReadInt64(best, 0x20) == key ? best : IntPtr.Zero;
    }
}
