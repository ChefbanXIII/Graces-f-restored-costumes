"""Namco "type 3" LZSS used by .MDL/.KK entries."""
import struct


def _window():
    w = bytearray(4096); k = 0
    for fill, n in ((0, 8), (255, 7)):
        for a in range(256):
            for j in range(n):
                if k < 4078:
                    w[k] = a if j % 2 == 0 else fill
                k += 1
    return w


def decompress(s):
    kind = s[0]; cs, us = struct.unpack('<II', s[1:9]); s = s[9:9 + cs]; w = _window()
    p = 4078 if kind == 1 else 4079; out = bytearray(); i = 0; fl = 0
    while i < len(s) and len(out) < us:
        fl >>= 1
        if not fl & 0x100:
            fl = s[i] | 0xFF00; i += 1
        if fl & 1:
            q = bytes([s[i]]); i += 1
        else:
            b0, b1 = s[i], s[i + 1]; i += 2; n = (b1 & 15) + 3; o = b0 | (b1 & 0xF0) << 4
            if kind == 3 and n == 18:
                r = b1 >> 4
                if r == 0:
                    n = b0 + 19; v = s[i]; i += 1
                else:
                    n = r + 3; v = b0
                q = bytes([v]) * n
            else:
                for _ in range(n):
                    c = w[o & 4095]; o += 1; out.append(c); w[p] = c; p = (p + 1) & 4095
                continue
        for c in q:
            w[p] = c; p = (p + 1) & 4095
        out += q
    return bytes(out)


def compress(d):
    n=len(d); H={}; prev=[-1]*n; toks=[]; out=bytearray(); fl=0; k=0; buf=bytearray()
    def best(i):
        if i+3>n: return 0,0
        j=H.get(d[i:i+3],-1); bl=0;bo=0;c=0; m=min(17,n-i)
        while j>=0 and i-j<=4078 and c<256:
            if d[j+bl:j+bl+1]==d[i+bl:i+bl+1]:
                l=3
                while l<m and d[j+l]==d[i+l]: l+=1
                if l>bl:
                    bl=l;bo=j
                    if l==m: break
            j=prev[j]; c+=1
        return bl,bo
    def ins(i):
        if i+3<=n: key=d[i:i+3]; prev[i]=H.get(key,-1); H[key]=i
    i=0
    while i<n:
        r=1
        while i+r<n and r<274 and d[i+r]==d[i]: r+=1
        l,o=best(i)
        if r>=4 and r>l: 
            t=bytes([r-19,0x0f,d[i]]) if r>=19 else bytes([d[i],((r-3)<<4)|0x0f]); step=r
        elif l>=3:
            for q in range(1): ins(i)
            l2,_=best(i+1) if i+1<n else (0,0)
            if l2>l: t=None; step=1
            else: O=(4079+o)&4095; t=bytes([O&255,((O>>4)&0xf0)|(l-3)]); step=l
        else: t=None; step=1
        if t is None: fl|=1<<k; buf.append(d[i])
        else: buf+=t
        start=i if H.get(d[i:i+3],-1)!=i else i+1
        for q in range(start,i+step): ins(q)
        i+=step; k+=1
        if k==8: out.append(fl); out+=buf; fl=0;k=0;buf=bytearray()
    if k: out.append(fl); out+=buf
    return bytes([3])+struct.pack('<II',len(out),n)+bytes(out)
