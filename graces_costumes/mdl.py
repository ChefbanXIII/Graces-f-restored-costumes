"""PS3 .MDL reading, and conversion to the little-endian layout used by the remaster.

Rebuilding costumes that exist on both sides gives byte-identical files.
Format knowledge: eArmada8/gracesf_model_tool (GPL-3.0).
"""
import struct
from array import array
import numpy as np


def secs(b):
    c, t, s, st_, x, ft = struct.unpack('>6I', b[4:28]); es = st_ >> 16
    e = [struct.unpack('>3I', b[t + i * es:t + i * es + 12]) for i in range(c - 1)]
    return [b[a:a + y] for a, _, y in e]


def u(b,o,n=1):
    r=struct.unpack_from('>%dI'%n,b,o); return r if n>1 else r[0]
def swap(b,I=(),H=()):
    """S par defaut; I = zones d'octets ; H = zones de mots 16 bits"""
    n=len(b); m=n//4*4
    x=array('I',b[:m]); x.byteswap(); o=bytearray(x.tobytes()+b[m:])
    for s,e in I: o[s:e]=b[s:e]
    for s,e in H:
        y=array('H',b[s:e]); y.byteswap(); o[s:e]=y.tobytes()
    return bytes(o)
def rel(b,o): return o+u(b,o)
def send(b,o): return b.index(b'\0',o)+1
def al(x,n): return (x+n-1)//n*n
def s0(b):
    n=u(b,12); o=28+n*4; lo,hi=[],[]
    for i in range(n):
        p=o+i*32+24; q=rel(b,p); lo.append(q); hi.append(send(b,q))
    return swap(b,I=[(min(lo),al(max(hi),4))])
def s1(b):
    nm,np=u(b,12),u(b,16); t=36+nm*48; I=[];H=[]; ends=[]
    nv=[u(b,36+i*32+16,4) for i in range(nm)]
    info=[]
    for i in range(nm):
        o=t+i*60; fl=u(b,o); idx=rel(b,o+24); vt=rel(b,o+28); nam=rel(b,o+52)
        I.append((nam//4*4,al(send(b,nam),4))) ; info.append((fl,idx,vt,nv[i]))
    for fl,idx,vt,v in info:
        c=u(b,idx); q=idx+4; k=sum(struct.unpack_from('>2H',b,q+4*j)[1] for j in range(c))
        H.append((q,q+4*c+al(k*2,4)))
        if fl&0xf00==0x100:
            o=vt
            for ci in range(c):
                for j in range(4):
                    st=28+4*j
                    for _ in range(v[j]): I.append((o+24,o+28)); o+=st
                if ci<c-1: v=u(b,o,4); o+=16
    # les noms sont contigus
    names=[x for x in I[:nm]]
    lo,hi=min(x[0] for x in names),len(b)//4*4; I=I[nm:]+[(lo,hi)]
    return swap(b,I,H)
def s5(b):
    nm=u(b,12); o=20; nt=[]
    for i in range(nm): k=u(b,o); nt.append(k); o+=32+8*k
    lo,hi=[],[]
    for i in range(nm):
        q=rel(b,o+4); lo.append(q); hi.append(send(b,q)); o+=16
        for _ in range(nt[i]): q=rel(b,o); lo.append(q); hi.append(send(b,q)); o+=8
    return swap(b,I=[(min(lo),al(max(hi),4))])
def s7(b):
    o=bytearray(b); n=al(len(b),32); o+=bytes(n-len(b)); o[4:8]=struct.pack('>I',n) if n!=len(b) else o[4:8]
    return bytes(o)
def s6(b):
    n=u(b,12)
    if not n: return swap(b)
    E=[u(b,20+12*i,3)+(28+12*i,) for i in range(n)]; st=sorted({o+p for _,_,o,p in E})+[len(b)]; I=[];H=[]
    for x,y in zip(st,st[1:]):
        f=u(b,x); quat=f>>12==4; p=x+4
        if f&0x300: k=u(b,x+4); p=x+12; q=al(p+k,4); I.append((p,q)); p=q; ln=8*k
        else: ln=8
        if quat: assert p+ln<=y,(hex(f),p,ln,y); H.append((p,p+ln))
    return swap(b,I,H)
def s3b(b):
    n=u(b,12)
    if not n: return swap(b)
    q=[rel(b,16+28*i+20) for i in range(n)]; return swap(b,I=[(min(q)//4*4,al(max(send(b,x) for x in q),4))])
def convert(ps,model,texids,asbel=False):
    S=secs(ps); assert len(S)==9
    O=[s0(S[0]),s1(S[1]),bytes(32),s3b(S[3]),S[4],s5(S[5]),s6(S[6]),s7(S[7]),bytes(32)]
    ids=struct.pack('<HHIHH',0xffff,1,model,0xff00,len(texids))+b''
    ids=b'\xff\xff\x01\x00'+struct.pack('<I',model)+b'\x00\xff'+bytes([len(texids),0])+struct.pack('<%dI'%len(texids),*texids)
    hz=al(0xa0+len(ids),32)
    h=bytearray(ps[:0xa0]); h[12:16]=struct.pack('>I',hz); h[16:24]=bytes.fromhex('000c0207' if asbel else '000c0007')+bytes.fromhex('00000200') ; o=hz
    for i,x in enumerate(O):
        p=al(len(x),32); h[0x1c+12*i:0x1c+12*i+12]=struct.pack('>3I',o,p,len(x)); o+=p
    h[0x1c+108:0x1c+112]=struct.pack('>I',o)
    return bytes(h)+ids.ljust(hz-0xa0,b'\0')+b''.join(x.ljust(al(len(x),32),b'\0') for x in O)
f4=lambda b,o,n:np.frombuffer(b,'>f4',n,o).astype(np.float32)
i4=lambda b,o,n:np.frombuffer(b,'>i4',n,o).astype(int)
st=lambda b,o:b[o:b.index(b'\0',o)].decode()
def skel(b):
    n=u(b,12); m=rel(b,24); ids=i4(b,28,n); o=28+4*n; R=[]
    for i in range(n):
        q=o+32*i; R.append(dict(id=int(ids[i]),raw=i4(b,q,6).tolist(),name=st(b,rel(b,q+24)),inv=f4(b,m+64*i,16).reshape(4,4),abs=f4(b,m+64*(n+i),16).reshape(4,4)))
    return R
def meshes(b,uvs):
    nm,np_=u(b,12),u(b,16); t=36+nm*48; nv=[u(b,36+i*32+16,4) for i in range(nm)]; box=[f4(b,36+i*32,4) for i in range(nm)]; pal=i4(b,t+60*nm,np_); R=[]
    for i in range(nm):
        o=t+60*i; w=u(b,o,15); idx=rel(b,o+24); vt=rel(b,o+28); fl=w[0]
        m=dict(flags=fl,mesh=w[1],sub=w[2],node=w[3],mat=w[4],uvoff=w[5],stride=w[8],fl2=w[9],nverts=w[10],nidx=w[11],unk=w[12],name=st(b,rel(b,o+52)),nv=nv[i],pal=pal,box=box[i],d1=f4(b,36+nm*32+16*i,4))
        c=u(b,idx); sc=[struct.unpack_from('>2H',b,idx+4+4*j) for j in range(c)]; q=idx+4+4*c; strips=[];base=0
        for a,k in sc: x=np.frombuffer(b,'>i2',k,q).astype(int); q+=2*k; strips.append((base,x)); base+=a
        m['strips']=strips; m['sc']=sc
        P=[];N=[];BI=[];W=[]
        if fl&0xf00==0x100:
            o=vt; v=nv[i]
            for ci in range(c):
                for j in range(4):
                    s=28+4*j; k=v[j]
                    if k:
                        a=np.frombuffer(b,np.uint8,k*s,o).reshape(k,s); fl_=a.copy().view('>f4').astype(np.float32)
                        P.append(fl_[:,:3]);N.append(fl_[:,3:6]);BI.append(a[:,24:28].astype(int)); ww=np.zeros((k,4),np.float32); ww[:,:j]=fl_[:,7:7+j]; ww[:,j]=1-ww[:,:j].sum(1); W.append(ww)
                    o+=k*s
                if ci<c-1: v=u(b,o,4); o+=16
            m['P'],m['N'],m['BI'],m['W']=map(np.concatenate,(P,N,BI,W))
        elif fl&0xf00==0x700:
            k=sum(nv[i]); a=f4(b,vt,6*k); m['P'],m['N']=a[:3*k].reshape(-1,3),a[3*k:].reshape(-1,3)
        elif fl&0xf00==0x400:
            k=w[10]; a=np.frombuffer(uvs,np.uint8,k*w[8],w[5]).reshape(k,w[8]).copy().view('>f4').astype(np.float32); m['P'],m['N']=a[:,:3],a[:,3:6]
        k=len(m['P']); s=w[8]; a=np.frombuffer(uvs,np.uint8,k*s,w[5]).reshape(k,s); 
        co=24 if fl&0xf00==0x400 else 0; m['col']=a[:,co:co+4]; m['uv']=[a[:,co+4+8*j:co+12+8*j].copy().view('>f4').astype(np.float32) for j in range(w[9]&15)]
        R.append(m)
    return R
def mats(b,e=">"):
    u=lambda b,o:struct.unpack_from(e+"I",b,o)[0]; rel=lambda b,o:o+u(b,o); f4=lambda b,o,n:np.frombuffer(b,e+"f4",n,o); i4=lambda b,o,n:np.frombuffer(b,e+"i4",n,o).astype(int)
    n=u(b,12); o=20; A=[]
    for i in range(n):
        k=u(b,o); A.append(dict(id=u(b,o+4),base=i4(b,o+8,6).tolist(),tex=[tuple(i4(b,o+32+8*j,2)) for j in range(k)])); o+=32+8*k
    for a in A:
        a['name']=st(b,rel(b,o+4)); a['u1']=(u(b,o),u(b,o+12)); o+=16; a['tn']=[]
        for _ in a['tex']: a['tn'].append((st(b,rel(b,o)),u(b,o+4))); o+=8
    for a in A:
        a['f']=f4(b,o,4).tolist(); o+=16; a['tf']=[f4(b,o+24*j,6).tolist() for j in range(len(a['tex']))]; o+=24*len(a['tex'])
    return A
def morphs(b):
    n=u(b,12); R=[]
    for i in range(n):
        o=16+28*i; w=u(b,o,7); d=rel(b,o+24); a=f4(b,d+4,6*w[4]).reshape(-1,6)
        R.append(dict(id=w[0],sub=w[1],mesh=w[2],k=w[3],nv=w[4],name=st(b,rel(b,o+20)),h=u(b,d),a=a))
    return R

def tex_names(b):
    """texture table (section 7, big-endian on both platforms): name -> (index, w, h, mips, format, offset)"""
    s=secs(b)[7]; R=[]
    for i in range(u(s,12)):
        o=24+28*i; w,h,m,f,p,off,_=u(s,o,7); R.append((st(s,o+16+p),w,h,m,f>>24,off))
    return R
