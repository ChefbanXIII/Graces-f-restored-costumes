"""Finds the PS3 costume DLC the user owns, in folders or zip files (decrypted files only)."""
import os, re, struct, zipfile
from .lz import decompress


class Dump:
    def __init__(self, paths):
        self.b, self.d, self.encrypted = {}, {}, 0
        for p in paths:
            self._walk(p)

    def _walk(self, p):
        if os.path.isdir(p):
            for r, _, f in os.walk(p):
                for x in f:
                    self._file(os.path.join(r, x))
        else:
            self._file(p)

    def _file(self, p):
        if p.lower().endswith('.zip'):
            try:
                z = zipfile.ZipFile(p)
            except (zipfile.BadZipFile, OSError):
                return
            for n in z.namelist():
                if re.search(r'contents\d{3}[bd]\.', n, re.I):
                    self._add(p + '!' + n, lambda z=z, n=n: z.read(n))
        elif re.search(r'contents\d{3}[bd]\.\w+$', p, re.I):
            self._add(p, lambda: open(p, 'rb').read())

    def _add(self, name, read):
        kind = re.search(r'contents(\d{3})([bd])\.\w+$', name, re.I); key = re.sub(r'contents(\d{3})[bd](\.\w+)$', r'contents\1\2', name, flags=re.I).lower()
        if kind[2].lower() == 'd':
            self.d.setdefault(key, read); return
        data = read()
        if data[:4] == b'NPD\0':
            self.encrypted += 1; return
        if data[:4] != b'FPS4':
            return
        v = data.find(b'\x12\x34\x56\x78')
        for m in re.finditer(rb'PCC(\d{3})\.ACF', data[:max(v, 0)]):
            self.b.setdefault(int(m[1]), (key, data))

    def record(self, pcc):
        """(title name ja, description ja, 120-byte tail, addon name ja, addon description ja, key) or None"""
        if pcc not in self.b:
            return None
        key, a = self.b[pcc]; v = a.find(b'\x12\x34\x56\x78'); h = struct.unpack('>16I', a[v + 8:v + 72]); size = (h[8] - h[6]) // h[7]
        ja = lambda x: x.split(b'\0')[0].decode('cp932', 'replace').replace('\\n', '\n')
        for j in range(h[7]):
            r = a[v + h[6] + j * size:][:size]; tail = r[-120:]
            if struct.unpack('>H', tail[22:24])[0] == pcc:
                ad = a[v + h[10]:]
                return dict(title=ja(r[4:68]), desc=ja(r[68:324]), tail=tail, addon=ja(ad[:64]), addon_desc=ja(ad[64:320]), key=key)
        return None

    def data(self, key):
        return self.d[key]() if key in self.d else None


def model(data, code):
    """decompressed .MDL called `code` in a contentsNNNd file"""
    for m in re.finditer(rb'FPS4\0\0\0\x04\0\0\0\x1c\0\0\x01', data):
        b = data[m.start():]; c, t, _, st, _, _ = struct.unpack('>6I', b[4:28]); es = st >> 16
        for i in range(c - 1):
            e = b[t + i * es:t + i * es + es]; a, x, y = struct.unpack('>3I', e[:12])
            if x and e[12:44].split(b'\0')[0] == code.encode() + b'.MDL':
                return decompress(b[a:a + y])
    return None
