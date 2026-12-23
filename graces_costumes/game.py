"""Read-only access to the Steam game: main archive (ZARC) and Unity bundles."""
import lzma, os, re, struct


def _crc(data, poly):
    c = 0xFFFFFFFF
    for x in data:
        c ^= x
        for _ in range(8):
            c = (c >> 1) ^ (poly if c & 1 else 0)
    return c ^ 0xFFFFFFFF


def path_hash(path):
    b = ('togf_usrdir/' + path).lower().encode()
    return struct.pack('>II', _crc(b, 0x10215681), _crc(b, 0x56811021))


def _lzma(props, data, n):
    p = props[0]
    f = [{'id': lzma.FILTER_LZMA1, 'dict_size': max(4096, int.from_bytes(props[1:5], 'little')), 'lc': p % 9, 'lp': p // 9 % 5, 'pb': p // 45}]
    return lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=f).decompress(data, n)


def _tlzc(d):
    if d[:4] != b'TLZC':
        return d
    size = int.from_bytes(d[12:16], 'little'); props = d[24:29]; nb = (size + 65535) // 65536; o = 29 + 2 * nb; out = b''
    for i in range(nb):
        c = int.from_bytes(d[29 + 2 * i:31 + 2 * i], 'little'); n = min(65536, size - len(out))
        if c == 0:
            out += d[o:o + n]; o += n
        else:
            out += _lzma(props, d[o:o + c], n); o += c
    return out


class Game:
    def __init__(self, root):
        self.root = root
        self.data = os.path.join(root, 'Tales of Graces f Remastered_Data')
        self.bundles = os.path.join(self.data, 'StreamingAssets', 'aa', 'StandaloneWindows64')
        self.arc = os.path.join(self.data, 'StreamingAssets', 'Archive', 'TOGf_USRDIR.zarc')
        for p in (self.bundles, self.arc):
            if not os.path.exists(p):
                raise SystemExit('Not a Tales of Graces f Remastered folder (missing %s)' % p)
        with open(self.arc, 'rb') as f:
            h = f.read(0x28)
            if h[:4] != b'ZARC':
                raise SystemExit('Unknown archive format: the game may have been updated.')
            toc, _, count = struct.unpack('>3I', h[8:20])
            raw = f.read(24 * count); self.sizes = f.read(toc - 0x28 - 24 * count)
        self.entries = {raw[i * 24:i * 24 + 8]: raw[i * 24 + 8:i * 24 + 24] for i in range(count)}

    def read(self, path):
        """Returns a file of the main archive, or None."""
        e = self.entries.get(path_hash(path))
        if e is None:
            return None
        left = int.from_bytes(e[0:5], 'big'); k = int.from_bytes(e[9:12], 'big'); out = []
        with open(self.arc, 'rb') as f:
            f.seek(int.from_bytes(e[12:16], 'big') * 128)
            while left > 0:
                n = min(65536, left); c = int.from_bytes(self.sizes[2 * k:2 * k + 2], 'big'); k += 1
                if c == 0:
                    out.append(f.read(n))
                else:
                    d = f.read(c); out.append(_lzma(d[:5], d[13:], n))
                left -= n
        return _tlzc(b''.join(out))

    def bundle_path(self, asset_id):
        return os.path.join(self.bundles, 'togf_model_assets_%d.bundle' % asset_id)

    def bundle(self, asset_id):
        with open(self.bundle_path(asset_id), 'rb') as f:
            return f.read()

    def asset_ids(self):
        return {int(m[1]) for x in os.listdir(self.bundles) if (m := re.match(r'togf_\w+?_assets_(\d+)\.', x))}


def find_steam_game():
    roots = []
    try:
        import winreg
        for hive, key, val in ((winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam', 'SteamPath'), (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Valve\Steam', 'InstallPath')):
            try:
                roots.append(winreg.QueryValueEx(winreg.OpenKey(hive, key), val)[0])
            except OSError:
                pass
    except ImportError:
        pass
    for r in list(roots):
        try:
            with open(os.path.join(r, 'steamapps', 'libraryfolders.vdf'), encoding='utf-8') as f:
                roots += [x.replace('\\\\', '\\') for x in re.findall(r'"path"\s+"([^"]+)"', f.read())]
        except OSError:
            pass
    for r in roots:
        p = os.path.join(r, 'steamapps', 'common', 'Tales of Graces f Remastered')
        if os.path.isdir(p):
            return p
    return None
