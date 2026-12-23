"""PS3 battle themes (ATRAC3+ inside .SE3) -> looping CRI ADX."""
import os, re, struct, subprocess, tempfile
import imageio_ffmpeg


def tracks(se3):
    """[(cue name, RIFF/AT3 file)] and the audio-less .SE3 kept by the remaster"""
    n, = struct.unpack('>I', se3[20:24]); names = [se3[24 + 48 * i:72 + 48 * i].split(b'\0')[0].decode() for i in range(n)]
    head = bytearray(se3[:24 + 48 * n]); head[12:16] = bytes(4)
    b = se3[struct.unpack('>I', se3[12:16])[0]:]; start, = struct.unpack('>I', b[16:20])
    pos = [i for i in range(0, start, 16) if b[i:i + 4] == b'at3\0']
    out = []
    for p in pos:
        size, off = struct.unpack('>2I', b[p + 0x14:p + 0x1C]); out.append(b[start + off:start + off + size])
    assert len(out) == n
    return list(zip(names, out)), bytes(head)


def gain(path, victory):
    """playback volume that gives a song the loudness of the game's own ones (-16 LUFS in battle, -15 for victory)"""
    p = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    m = re.findall(rb'I:\s+(-?[\d.]+) LUFS', p.stderr)
    return max(.05, min(.7, 10 ** (((-15 if victory else -16) - float(m[-1])) / 20))) if m else .45


def to_adx(at3, path):
    """writes an ADX v4 with the original loop points; returns its length in samples"""
    i = at3.index(b'smpl'); start, end = struct.unpack('<2I', at3[i + 52:i + 60])
    i = at3.index(b'fact'); skip = struct.unpack('<I', at3[i + 16:i + 20])[0]
    start -= skip; end += 1 - skip; pad = -start % 32
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory() as t:
        a, p, x = (os.path.join(t, n) for n in ('a.at3', 'a.pcm', 'a.adx'))
        with open(a, 'wb') as f:
            f.write(at3)
        subprocess.run([ff, '-v', 'error', '-y', '-i', a, '-f', 's16le', p], check=True, stderr=subprocess.DEVNULL)
        with open(p, 'rb') as f:
            pcm = bytes(4 * pad) + f.read()[4 * skip:4 * (skip + end)]
        n = len(pcm) // 4; assert n == end + pad; blocks = (n + 31) // 32
        with open(p, 'wb') as f:
            f.write(pcm + bytes(4 * (blocks * 32 - n)))
        subprocess.run([ff, '-v', 'error', '-y', '-f', 's16le', '-ar', '48000', '-ac', '2', '-i', p, '-c:a', 'adpcm_adx', '-f', 'adx', x], check=True)
        with open(x, 'rb') as f:
            d = f.read()
    h = struct.unpack('>H', d[2:4])[0] + 4; body = d[h:h + blocks * 36]; assert len(body) == blocks * 36
    loop = (start + pad) // 32 * 36; hd = 0x800 - loop % 0x800
    if hd < 0x100:
        hd += 0x800
    H = bytearray(hd)
    H[0:0x14] = struct.pack('>2H4B2IH2B', 0x8000, hd - 4, 3, 18, 4, 2, 48000, n, 500, 4, 0)
    H[0x20:0x38] = struct.pack('>4H4I', pad, 1, 0, 1, start + pad, hd + loop, n, hd + blocks * 36); H[-6:] = b'(c)CRI'
    with open(path, 'wb') as f:
        f.write(H + body + struct.pack('>2H', 0x8001, 14) + bytes(14))
    return n
