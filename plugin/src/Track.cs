using System;
using System.IO;
using System.Runtime.InteropServices;

/// <summary>One added song: ADX file decoded to a looping 16-bit WAVE kept in unmanaged memory.</summary>
public class Track
{
    public string File; public long Samples; public double Gain = 0.45; public IntPtr Data; public int Size;
    long loopStart, loopEnd; // in samples, 0 = plays once

    /// <summary>position in the song, in ms, from the time elapsed since it started</summary>
    public long Position(long ms)
    {
        long s = loopStart * 1000 / 48000, e = loopEnd * 1000 / 48000;
        return Math.Max(1, e > s && ms >= e ? s + (ms - s) % (e - s) : ms); // the game takes 0 for "not started yet"
    }

    public void Load()
    {
        lock (this)
        {
            if (Data != IntPtr.Zero) return;
            byte[] w = ToWave(System.IO.File.ReadAllBytes(File), Gain);
            if (w[72] == 1) { loopStart = BitConverter.ToInt32(w, 88); loopEnd = BitConverter.ToInt32(w, 92) + 1L; }
            IntPtr p = Marshal.AllocHGlobal(w.Length); Marshal.Copy(w, 0, p, w.Length);
            Size = w.Length; Data = p; // kept until the game closes: the audio thread reads it while playing
        }
    }

    static int B32(byte[] d, int o) { return d[o] << 24 | d[o + 1] << 16 | d[o + 2] << 8 | d[o + 3]; }
    static void L32(byte[] d, int o, int v) { d[o] = (byte)v; d[o + 1] = (byte)(v >> 8); d[o + 2] = (byte)(v >> 16); d[o + 3] = (byte)(v >> 24); }
    static void Tag(byte[] d, int o, string s) { for (int i = 0; i < 4; i++) d[o + i] = (byte)s[i]; }

    /// <summary>ADX v4 (standard 4-bit, 18-byte blocks, stereo, 48 kHz, not encrypted) as written by the patcher.
    /// The game plays its own battle songs at 0.4 - 0.6 (volume stored in each cue): gain does the same here.</summary>
    public static byte[] ToWave(byte[] d, double gain)
    {
        if (!(gain > 0 && gain <= 0.8)) gain = 0.45; // never louder than the game
        int g = (int)(gain * 65536);
        if (d.Length < 0x40 || d[0] != 0x80 || d[1] != 0 || d[4] != 3 || d[5] != 18 || d[6] != 4 || d[7] != 2 || B32(d, 8) != 48000 || d[0x13] != 0)
            throw new InvalidDataException("unexpected ADX header");
        int start = (d[2] << 8 | d[3]) + 4, n = B32(d, 12); bool loop = B32(d, 0x24) == 1; int ls = B32(d, 0x28), le = B32(d, 0x30);
        if (n <= 0 || start + (long)(n + 31) / 32 * 36 > d.Length || loop && (ls < 0 || le <= ls || le > n)) throw new InvalidDataException("damaged ADX");
        double z = Math.Cos(2 * Math.PI * (d[0x10] << 8 | d[0x11]) / 48000), a = Math.Sqrt(2) - z, b = Math.Sqrt(2) - 1, c = (a - Math.Sqrt((a + b) * (a - b))) / b;
        int c1 = (int)Math.Round(c * 8192), c2 = (int)Math.Round(c * c * -4096);
        const int H = 12 + 24 + 68 + 8; var w = new byte[H + n * 4];
        Tag(w, 0, "RIFF"); L32(w, 4, w.Length - 8); Tag(w, 8, "WAVE");
        Tag(w, 12, "fmt "); L32(w, 16, 16); w[20] = 1; w[22] = 2; L32(w, 24, 48000); L32(w, 28, 192000); w[32] = 4; w[34] = 16;
        Tag(w, 36, "smpl"); L32(w, 40, 60); L32(w, 52, 20833); L32(w, 56, 60);
        if (loop) { L32(w, 72, 1); L32(w, 88, ls); L32(w, 92, le - 1); }
        Tag(w, 104, "data"); L32(w, 108, n * 4);
        for (int ch = 0; ch < 2; ch++)
        {
            int h1 = 0, h2 = 0;
            for (int s = 0, p = start + ch * 18; s < n; s += 32, p += 36)
            {
                int scale = d[p] << 8 | d[p + 1];
                for (int i = 0; i < 32 && s + i < n; i++)
                {
                    int q = d[p + 2 + (i >> 1)]; q = (i & 1) == 0 ? q >> 4 : q & 15; if (q > 7) q -= 16;
                    int v = q * scale + (c1 * h1 + c2 * h2 >> 12); if (v > 32767) v = 32767; else if (v < -32768) v = -32768;
                    h2 = h1; h1 = v; int o = H + (s + i) * 4 + ch * 2; int x = (int)((long)v * g >> 16); w[o] = (byte)x; w[o + 1] = (byte)(x >> 8);
                }
            }
        }
        return w;
    }
}
