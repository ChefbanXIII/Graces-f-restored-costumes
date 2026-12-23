"""Turns a PS3 costume DLC into a folder the RestoredCostumes plugin can load."""
import hashlib, os, re, shutil, struct, zipfile
import numpy as np
import UnityPy
from . import audio, lz, mdl, ps3, unity
from .catalog import COSTUMES, DONORS, STUBS

P = struct.pack
LANG = ['ja', 'en', 'de', 'fr', 'es', 'it', 'ru', 'ko', 'tc', 'sc']
md = lambda s: hashlib.md5(('restored:' + s).encode()).hexdigest()
al32 = lambda n: (n + 31) // 32 * 32


def pack_entries(b):
    c, t, h, st, _, ft = struct.unpack('>6I', b[4:28]); es = st >> 16; out = []
    for i in range(c - 1):
        p = t + i * es; a, x, y = struct.unpack('>3I', b[p:p + 12]); out.append((p, b[p + 12:p + 44].split(b'\0')[0], b[a:a + y] if x else b''))
    return h, t + es * (c - 1), ft, out


class Tools:
    """things read once from the user's own game"""

    def __init__(self, game, log):
        self.game = game; self.materials = []; self.tex_ids = {}; self.stubs = {}
        for n in DONORS:
            pack = game.read('btl/acf/pcc%03d.acf' % n)
            if not pack:
                continue
            m = lz.decompress(pack_entries(pack)[3][0][2]); mid = struct.unpack_from('<I', m, 0xA4)[0]; ids = struct.unpack_from('<%dI' % m[0xAA], m, 0xAC)
            names = [t[0] for t in mdl.tex_names(m)]; code = pack_entries(pack)[3][0][1].decode()[:-4]
            for nm, i in zip(names, ids):
                self.tex_ids.setdefault(nm, i)
            for stub, (_, model) in STUBS.items():
                if model == mid:
                    self.stubs[stub] = dict(pack=pack, model=mid, tex=dict(zip(names, ids)))
            if not os.path.exists(game.bundle_path(mid)):
                continue
            defs = {x['id']: x for x in mdl.mats(mdl.secs(m)[5], '<')}; u = unity.U(game.bundle(mid)); fx = lambda pp: (u.ext(pp['m_FileID']), pp['m_PathID'])
            for q in u.of('Material'):
                t = u.R[q]; d = defs.get(int(t['m_Name'].rsplit('_', 1)[1]))
                if d:
                    self.materials.append(dict(char=code[:4], cls=(d['base'][0], len(d['tex'])), name=d['name'], t=t, shader=fx(t['m_Shader']), tex={a: fx(c['m_Texture']) for a, c in t['m_SavedProperties']['m_TexEnvs']}))
        assert len(self.stubs) == len(STUBS), 'template costumes not found'
        r = game.read('dlc/contents009b.edat'); self.record = r[0x140 + 80:][:5252]; self.addon = r[0x140 + 80 + 5252:][:5128]


# ---------------------------------------------------------------- textures
def cab_of(env):
    b = list(env.files.values())[0]
    return b, [k for k in b.files if '.' not in k][0]


def image_of(data):
    """(width, height, unity format, mips, raw bytes, bottom-up) of the texture stored in a bundle"""
    env = UnityPy.load(data)
    for o in env.objects:
        if o.type.name == 'Texture2D':
            t = o.read_typetree(); raw = bytes(t['image data']) or bytes(o.read().get_image_data())
            return t['m_Width'], t['m_Height'], t['m_TextureFormat'], t['m_MipCount'], raw


def ps3_image(model, name):
    """DXT data of a PS3 texture, flipped vertically for Unity"""
    s = mdl.secs(model)[8]
    for n, w, h, mips, fmt, off in mdl.tex_names(model):
        if n != name:
            continue
        bs = {0x86: 8, 0x88: 16}[fmt & ~0x20]; out = b''; k = 0
        while k < mips and w >> k >= 4 and h >> k >= 4:
            bw, bh = (w >> k) // 4, (h >> k) // 4; a = np.frombuffer(s, np.uint8, bw * bh * bs, off).reshape(bh, bw, bs)[::-1].copy(); off += bw * bh * bs; k += 1
            if bs == 16:      # alpha: 4 rows of 12 bits
                v = np.zeros((bh, bw), np.uint64)
                for i in range(6):
                    v |= a[..., 2 + i].astype(np.uint64) << np.uint64(8 * i)
                r = np.zeros_like(v); m = np.uint64(0xFFF)
                for i in range(4):
                    r |= (v >> np.uint64(12 * i) & m) << np.uint64(36 - 12 * i)
                for i in range(6):
                    a[..., 2 + i] = (r >> np.uint64(8 * i) & np.uint64(255)).astype(np.uint8)
            a[..., bs - 4:] = a[..., bs - 4:][..., ::-1]; out += a.tobytes()
        return w, h, 10 if bs == 8 else 12, k, out
    raise KeyError(name)


def rename_bundle(data, newcab, newname, guid, ext, texture=None, name=None):
    """gives a copy of a bundle its own identity; ext maps old archive names to new ones"""
    e = UnityPy.load(data); b, old = cab_of(e); inline = False
    for o in e.objects:
        if o.type.name == 'AssetBundle':
            t = o.read_typetree(); t['m_Name'] = t['m_AssetBundleName'] = newname; t['m_Container'] = [(guid, v) for _, v in t['m_Container']]
            t['m_Dependencies'] = [('cab-' + ext[x[4:]]) if x[4:] in ext else x for x in t['m_Dependencies']]; o.save_typetree(t)
        elif o.type.name == 'Texture2D':
            t = o.read_typetree()
            if texture:
                w, h, f, k, raw = texture
                t.update(m_Name=name, m_Width=w, m_Height=h, m_TextureFormat=f, m_MipCount=k, m_CompleteImageSize=len(raw), m_StreamData=dict(offset=0, size=0, path='')); t['image data'] = raw if isinstance(t['image data'], bytes) else list(raw); inline = True
            elif t['m_StreamData']['path']:
                t['m_StreamData']['path'] = t['m_StreamData']['path'].replace(old, newcab)
            o.save_typetree(t)
    s = b.files[old]
    for x in s.externals:
        for a, z in ext.items():
            x.path = x.path.replace(a, z)
    files = {}
    for k, v in list(b.files.items()):
        if inline and '.' in k:
            continue
        n = k.replace(old, newcab); v.name = n; files[n] = v
    b.files = files; s.mark_changed()
    return b.save(packer='lz4')


class HD:
    """optional: V's mod (Switch/PC DLC ports), used for its upscaled textures and for the Wii-only costume"""

    def __init__(self, path):
        self.z = zipfile.ZipFile(path); self.n = self.z.namelist()

    def folder(self, name):
        r = {}
        for n in self.n:
            if '/Windows/%s/' % name in n and (m := re.search(r'_(\d+)\.bundle$', n)):
                r[int(m[1])] = n
        return {k: self.z.read(v) for k, v in r.items()}

    def textures(self, folder, model):
        """PS3 texture name -> image, matched on identical vertices and UVs"""
        f = self.folder(folder); S = mdl.secs(model); M = {m['id']: m for m in mdl.mats(S[5])}; pts = {}; votes = {}; cabs = {}; main = None
        for i, d in f.items():
            u = unity.U(d)
            if u.of('Mesh'):
                main = u
            else:
                cabs[cab_of(u.env)[1].lower()] = i
        if not main:
            return {}
        for m in mdl.meshes(S[1], S[2]):
            for p, t in zip(m['P'], m['uv'][0]):
                pts.setdefault(tuple(p.round(1).tolist()), []).append((t[0], 1 - t[1], M[m['mat']]['tn'][0][0]))
        R = main.R
        for x in main.of('SkinnedMeshRenderer'):
            v = unity.vb(R[R[x]['m_Mesh']['m_PathID']]); te = dict(R[R[x]['m_Materials'][0]['m_PathID']]['m_SavedProperties']['m_TexEnvs'])['_BaseMap']['m_Texture']; cab = main.ext(te['m_FileID']).split('/')[-1].lower()
            for p, t in zip(v[0], v[4]):
                for q in pts.get(tuple(p.round(1).tolist()), []):
                    if abs(q[0] - t[0]) < .004 and abs(q[1] - t[1]) < .004:
                        c = votes.setdefault(q[2], {}); c[cab] = c.get(cab, 0) + 1; break
        best = {n: max(c, key=c.get) for n, c in votes.items()}
        return {n: image_of(f[cabs[c]]) for n, c in best.items() if c in cabs}


# ---------------------------------------------------------------- one outfit
def make_pack(stub, code, base, model_data):
    """costume pack read by the engine; the other entries come from the template"""
    a = stub['pack']; h, last, ft, E = pack_entries(a); H = bytearray(a[:h]); body = b''
    weapon = lambda c: b'S' + c[:3].encode() + b'00' + c[6:].encode()
    for i, (p, name, d) in enumerate(E):
        if not d:
            continue
        if i == 0:
            d = lz.compress(model_data); assert lz.decompress(d) == model_data
        name = name.replace(base.encode(), code.encode()).replace(weapon(base), weapon(code))
        H[p + 12:p + 44] = name.ljust(32, b'\0'); n = al32(len(d)); H[p:p + 12] = P('>3I', h + len(body), n, len(d)); body += d + bytes(n - len(d))
    H[last:last + 4] = P('>I', h + len(body)); z = bytes(H).find(P('<I', stub['model']), ft); assert z > 0
    H[z:z + 4] = model_data[0xA4:0xA8]
    return bytes(H) + body


def outfit(T, o, src, hd, out, lines, log):
    stub = T.stubs[o['stub']]; code, base, model = o['code'], o['stub'], o['model']; clone = stub['model']; tex = o['tex']; files = {}
    new_id = lambda k: tex[k] if isinstance(tex, (list, tuple)) else tex + k
    if src:
        names = [t[0] for t in mdl.tex_names(src)]; shared = {n for n in names if n in stub['tex']}; own = [n for n in names if n not in shared and not n.endswith('_S')]
        free = sorted(i for n, i in stub['tex'].items() if n not in shared and not n.startswith(('FACE_', 'LIGHT')))
        byname = {i: n for n, i in stub['tex'].items()}; better = hd.textures(o['hd'], src) if hd else {}; slot = {}
        for n in sorted(own, key=lambda n: not any(byname[i].split('_')[0] == n.split('_')[0] for i in free)):
            i = next((i for i in free if byname[i].split('_')[0] == n.split('_')[0]), free[0])
            free.remove(i); slot[n] = i
        order = sorted(slot, key=slot.get); ids = {n: new_id(k) for k, n in enumerate(order)}
        cab = {i: cab_of(UnityPy.load(T.game.bundle(i)))[1][4:] for i in slot.values()}; ext = {cab[slot[n]]: md('cab%d' % ids[n]) for n in slot}
        for n in order:
            if n in better: img, how = better[n], 'HD'
            elif n in T.tex_ids: img, how = image_of(T.game.bundle(T.tex_ids[n])), 'game'
            else: img, how = ps3_image(src, n), 'PS3'
            i = ids[n]; files[i] = (slot[n], rename_bundle(T.game.bundle(slot[n]), 'CAB-' + md('cab%d' % i), md('name%d' % i) + '.bundle', md('guid%d' % i), ext, img, n)); log('    %-16s %4dx%-4d %s' % (n, img[0], img[1], how))
        plain = rename_bundle(T.game.bundle(clone), 'CAB-' + md('cab%d' % model), md('name%d' % model) + '.bundle', md('guid%d' % model), ext)
        # where each texture lives: (archive, object id)
        ref = {}
        where = lambda data: (cab_of(UnityPy.load(data))[1], [x.path_id for x in UnityPy.load(data).objects if x.type.name == 'Texture2D'][0])
        paths = {x.path.split('/')[-1].lower(): x.path for x in unity.U(plain).sf.externals}
        for n in names:
            if n.endswith('_S'): continue
            c, pid = where(files[ids[n]][1] if n in ids else T.game.bundle(stub['tex'][n])); ref[n] = (paths[c.lower()], pid)
        number = {n: ids.get(n) or stub['tex'].get(n) for n in names}
        for n in names:           # second (gloss) maps have no counterpart in the remaster
            if n.endswith('_S'):
                number[n] = next(v for k, v in number.items() if k[:5] == n[:5] and not k.endswith('_S'))
        prefab = unity.build(src, plain, code, ref, '%s/%d' % (code, model), T.materials, lambda *a: None)
        data = mdl.convert(src, model, [number[n] for n in names], code[:4] == 'ASBE')
    else:                          # no PS3 version: V's mesh on the template's skeleton
        f = hd.folder(o['hd']); ids = {i: new_id(k) for k, i in enumerate(x for x in sorted(f) if x != clone)}
        ext = {cab_of(UnityPy.load(f[i]))[1][4:]: md('cab%d' % n) for i, n in ids.items()}
        for i, n in ids.items():
            files[n] = (i, rename_bundle(f[i], 'CAB-' + md('cab%d' % n), md('name%d' % n) + '.bundle', md('guid%d' % n), ext))
        prefab = rename_bundle(f[clone], 'CAB-' + md('cab%d' % model), md('name%d' % model) + '.bundle', md('guid%d' % model), ext)
        m = bytearray(lz.decompress(pack_entries(stub['pack'])[3][0][2])); m[0xA4:0xA8] = P('<I', model)
        for k in range(m[0xAA]):
            i, = struct.unpack_from('<I', m, 0xAC + 4 * k); struct.pack_into('<I', m, 0xAC + 4 * k, ids.get(i, i))
        data = bytes(m)
    for n, (i, d) in sorted(files.items()):
        with open(os.path.join(out, '%d.bundle' % n), 'wb') as f:
            f.write(d)
        lines.append('texture|%d|%d|%d.bundle|%s' % (n, i, n, md('guid%d' % n)))
    with open(os.path.join(out, '%d.bundle' % model), 'wb') as f:
        f.write(prefab)
    acf = 'pcc%03d.acf' % o['pcc']; pack = make_pack(stub, code, base, data)
    with open(os.path.join(out, acf), 'wb') as f:
        f.write(pack)
    lines += ['model|%d|%d|%d.bundle|%s' % (model, clone, model, md('guid%d' % model)), 'file|acf/%s|%s' % (acf, acf)]
    return acf.upper().encode(), pack


# ---------------------------------------------------------------- DLC record
def put(b, o, text):
    e = text.encode(); assert len(e) < 256, text; b[o:o + 256] = e + bytes(256 - len(e))


def dlc_file(num, recs, files, addon):
    """contentsNNNb.edat; files = [(name, padded size, size)]"""
    n = len(files); es = 0x2C; ft = 0x1C + es * (n + 1); sub = al32(ft + 12); s = bytearray(sub); s[:0x1C] = b'FPS4' + P('>6I', n + 1, 0x1C, 0, 0x002C000F, 0x01010000, ft); o = 0
    for i, (nm, pad, size) in enumerate(files):
        e = 0x1C + i * es; s[e:e + 12] = P('>3I', o, pad, size); s[e + 12:e + 12 + len(nm)] = nm; o += pad
    s[0x1C + n * es:0x20 + n * es] = P('>I', o); s[ft:ft + 4] = b'pack'
    r = len(recs) * 5252; tot = 80 + r + 5136; x = 80 + 132 * len(recs) + 16
    v = P('>2I', 0x12345678, 0x50) + P('>16I', 80, 0, 80, 0, 80, 0, 80, len(recs), 80 + r, 0, 80 + r, 1, tot, 0, tot, 0) + P('>2I', x, 0) + b''.join(recs) + addon + P('>I', num) + b'\0\0\0d'
    pad = al32(len(v)); h = bytearray(0xC0); nm = b'CONTENTS%03d.B' % num; h[:0x1C] = b'FPS4' + P('>6I', 3, 0x1C, 0xC0, 0x002C000F, 0, 0xA0)
    h[0x1C:0x28] = P('>3I', 0xC0, sub, sub); h[0x28:0x28 + len(nm)] = nm; h[0x48:0x54] = P('>3I', 0xC0 + sub, pad, x); nm += b'IN'; h[0x54:0x54 + len(nm)] = nm
    h[0x74:0x78] = P('>I', 0xC0 + sub + al32(x)); h[0xA0:0xA4] = b'pack'
    return bytes(h) + bytes(s) + v + bytes(pad - len(v))


def costume(T, c, dump, hd, root, log):
    out = os.path.join(root, c['folder']); tmp = out + '.tmp'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    num, order = c['slot']; lines = ['slot|%d|%d' % (num, order)]; F = []; body = b''; recs = []; ja = c.get('ja'); first = None
    for o in c['outfits']:
        src = None
        if not c.get('hd_only'):
            r = dump.record(o['pcc']); d = dump.data(r['key']); src = d and ps3.model(d, o['code'])
            if not src:
                raise RuntimeError('data file (contentsNNND) missing or unreadable')
            if first is None and d[:4] == b'SE3 ':       # battle music
                tr, bank = audio.tracks(d); nm = tr[0][0]; nm = 'ADDSD' + nm[5:].rsplit('_', 1)[0]; bank_file = nm.lower() + '.se3'
                for cue, at3 in tr:
                    adx = os.path.join(tmp, cue + '.adx'); n = audio.to_adx(at3, adx); lines.append('music|%s|%s.adx|%d|%.2f' % (cue, cue, n, audio.gain(adx, '_R' in cue[-3:]))); log('    music %s' % cue)
                with open(os.path.join(tmp, bank_file), 'wb') as f:
                    f.write(bank)
                lines.append('file|%s|%s' % (bank_file, bank_file)); pad = al32(len(bank)); F.append((nm.encode() + b'.SE3', pad, len(bank))); body += bank.ljust(pad, b'\0')
            tail = r['tail']
        else:
            r = ja; tail = bytes.fromhex('023014000001000200000000000700320001000300 8c'.replace(' ', '')) + P('>H', o['pcc']) + bytes.fromhex('0001000500070032') + bytes(88)
        first = first or r; name, pack = outfit(T, o, src, hd, tmp, lines, log); F.append((name, len(pack), len(pack))); body += pack
        R = bytearray(T.record); R[:4] = P('>I', o['title'])
        for i, l in enumerate(LANG):
            put(R, 8 + 256 * i, r['title'] if l == 'ja' else o['name'].get(l, o['name']['en'])); put(R, 0xA0C + 256 * i, r['desc'] if l == 'ja' else o['desc'].get(l, o['desc']['en']))
        R[-120:] = tail; recs.append(bytes(R))
    A = bytearray(T.addon); desc = c.get('addon_desc') or c['outfits'][0]['desc']
    for i, l in enumerate(LANG):
        put(A, 4 + 256 * i, first['addon'] if l == 'ja' else c['addon'].get(l, c['addon']['en'])); put(A, 2568 + 256 * i, first.get('addon_desc', first['desc']) if l == 'ja' else desc.get(l, desc['en']))
    for k, d in (('b', dlc_file(num, recs, F, bytes(A))), ('d', body)):
        n = 'contents%03d%s.edat' % (num, k); lines.append('file|%s|%s' % (n, n))
        with open(os.path.join(tmp, n), 'wb') as f:
            f.write(d)
    with open(os.path.join(tmp, 'costume.txt'), 'w', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
    shutil.rmtree(out, ignore_errors=True); os.rename(tmp, out)
