"""Builds the Unity prefab of a costume from the original PS3 skeleton, skinning and morphs."""
import copy, hashlib, re, struct, zlib
import numpy as np
import UnityPy
from .mdl import *

SZ={0:4,1:2,2:1,10:4}
def vb(me):
    v=me['m_VertexData']; n=v['m_VertexCount']; C=v['m_Channels']; d=bytes(v['m_DataSize']); st_={}
    for c in C:
        k=c['dimension']&15
        if k: st_[c['stream']]=max(st_.get(c['stream'],0),(c['offset']+SZ[c['format']]*k+3)//4*4)
    off={};o=0
    for s in sorted(st_): off[s]=o; o=(o+st_[s]*n+15)//16*16
    out={}
    for i,c in enumerate(C):
        k=c['dimension']&15
        if k:
            a=np.frombuffer(d,np.uint8,st_[c['stream']]*n,off[c['stream']]).reshape(n,-1)[:,c['offset']:c['offset']+SZ[c['format']]*k]
            out[i]=a.copy().view({0:'<f4',1:'<f2',2:'u1',10:'<u4'}[c['format']])
    return out
def tris(m):
    T=[]
    for base,x in m['strips']:
        run=[]
        for v in list(x)+[-1]:
            if v==-1:
                for j in range(len(run)-2):
                    t=(run[j],run[j+1],run[j+2]) if j%2==0 else (run[j],run[j+2],run[j+1])
                    if len(set(t))==3: T.append(t)
                run=[]
            else: run.append(int(v)+base)
    return np.array(T)
class U:
    def __init__(s,data):
        s.env=UnityPy.load(data); s.b=list(s.env.files.values())[0]; s.sf=[x for q,x in s.b.files.items() if '.' not in q][0]; s.O=s.sf.objects
        s.R={k:o.read_typetree() for k,o in s.O.items()}; s.ty={k:o.type.name for k,o in s.O.items()}
    def of(s,t): return [k for k in s.R if s.ty[k]==t]
    def ext(s,fid): return s.sf.externals[fid-1].path if fid else ''
def pid(*a):
    return int.from_bytes(hashlib.md5('/'.join(map(str,a)).encode()).digest()[:8],'little',signed=True)
P=lambda p,f=0:{'m_FileID':f,'m_PathID':p}
V3=lambda a:dict(zip('xyz',map(float,a)))
def quat(R):
    # matrice de rotation (colonnes=axes) -> quaternion
    m=R; t=np.trace(m)
    K=np.array([[m[0,0]-m[1,1]-m[2,2],0,0,0],[m[0,1]+m[1,0],m[1,1]-m[0,0]-m[2,2],0,0],[m[0,2]+m[2,0],m[1,2]+m[2,1],m[2,2]-m[0,0]-m[1,1],0],[m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],t]])/3
    w,v=np.linalg.eigh(K+np.tril(K,-1).T); return v[:,3]
def tangents(Po,N,uv,T):
    e1=Po[T[:,1]]-Po[T[:,0]];e2=Po[T[:,2]]-Po[T[:,0]];d1=uv[T[:,1]]-uv[T[:,0]];d2=uv[T[:,2]]-uv[T[:,0]]
    r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; r=np.where(np.abs(r)<1e-12,1e-12,r)
    s=(e1*d2[:,1:2]-e2*d1[:,1:2])/r[:,None]; t=(e2*d1[:,0:1]-e1*d2[:,0:1])/r[:,None]; S=np.zeros_like(Po,dtype=np.float64);Q=S.copy()
    for c in range(3): np.add.at(S,T[:,c],s); np.add.at(Q,T[:,c],t)
    t=S-N*(S*N).sum(1,keepdims=True); l=np.linalg.norm(t,axis=1); bad=l<1e-9
    t[bad]=np.cross(N[bad],[0,1,0.01]); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-12
    w=np.where((np.cross(N,t)*Q).sum(1)<0,-1.,1.); return np.concatenate([t,w[:,None]],1).astype('<f4')
def make_vd(Po,N,uvs,col,W,BI,T):
    n=len(Po); C=[dict(stream=0,offset=0,format=0,dimension=0) for _ in range(14)]
    s0_=np.concatenate([Po,N,tangents(Po,N,uvs[0],T)],1).astype('<f4').tobytes()
    C[0]=dict(stream=0,offset=0,format=0,dimension=3);C[1]=dict(stream=0,offset=12,format=0,dimension=3);C[2]=dict(stream=0,offset=24,format=0,dimension=4);C[3]=dict(stream=1,offset=0,format=2,dimension=4)
    a=[col.astype(np.uint8)]
    for i,x in enumerate(uvs): C[4+i]=dict(stream=1,offset=4+8*i,format=0,dimension=2); a.append(x.astype('<f4').copy().view(np.uint8).reshape(n,8))
    s1_=np.concatenate(a,1).tobytes()
    if W is None: C[13]=dict(stream=2,offset=0,format=10,dimension=1); s2_=BI.astype('<u4').tobytes()
    else:
        k=W.shape[1]; C[12]=dict(stream=2,offset=0,format=0,dimension=k);C[13]=dict(stream=2,offset=4*k,format=10,dimension=k)
        s2_=np.concatenate([W.astype('<f4').copy().view(np.uint8).reshape(n,-1),BI.astype('<u4').copy().view(np.uint8).reshape(n,-1)],1).tobytes()
    p=lambda b:b.ljust((len(b)+15)//16*16,b'\0'); return dict(m_VertexCount=n,m_Channels=C,m_DataSize=p(s0_)+p(s1_)+s2_)
def aabb(lo,hi): return dict(m_Center=V3((lo+hi)/2),m_Extent=V3((hi-lo)/2))
def build(ps,base,code,texref,seed,DM,log=print):
    """ps: MDL PS3 ; base: octets du bundle deja installe ; texref: nom de texture PS3 -> (chemin externe, pathID)"""
    S=secs(ps); SK=skel(S[0]); M=meshes(S[1],S[2]); MT=mats(S[5]); Q=morphs(S[3]); u_=U(base); R,O,ty=u_.R,u_.O,u_.ty; new={}
    go=lambda k:R[R[k]['m_GameObject']['m_PathID']]; tf=u_.of('Transform'); tn={go(k)['m_Name']:k for k in tf}; root=[k for k in tf if not R[k]['m_Father']['m_PathID']][0]; bp=tn.get('BoneParent',0) or root; flat='BoneParent' in tn
    tpl_t=copy.deepcopy(R[tn['UNITY_DUMMY_BONE_100000']]); tpl_g=copy.deepcopy(go(tn['UNITY_DUMMY_BONE_100000'])); smrs=u_.of('SkinnedMeshRenderer')
    basemesh={}
    for k in smrs:
        me=R[R[k]['m_Mesh']['m_PathID']]; basemesh[me['m_Name']]=(k,me,vb(me))
    tpl_s=copy.deepcopy(R[smrs[0]]); tpl_m=[copy.deepcopy(v[1]) for n,v in basemesh.items() if not v[1]['m_Shapes']['channels']][0]
    pick={t:[O[k] for k in O if ty[k]==t][0] for t in ('GameObject','Transform','SkinnedMeshRenderer','Mesh','Material')}
    pcs={go(k)['m_Name']:k for k in u_.of('ParentConstraint')}
    def add(t,p,d): assert p not in new; new[p]=(pick[t],d); return p
    # externes
    def fid(path):
        if not path: return 0
        for i,x in enumerate(u_.sf.externals):
            if x.path==path: return i+1
        raise KeyError(path)
    # os
    bid={b['id']:b for b in SK}; bt={}; kids=[]; pcomp=[]
    def bone(name,p,r,s=(1,1,1),father=None):
        g=pid(seed,'go',name); t=pid(seed,'tf',name); G=copy.deepcopy(tpl_g); G['m_Name']=name; G['m_Component']=[{'component':P(t)}]
        X=copy.deepcopy(tpl_t); X['m_GameObject']=P(g); X['m_LocalPosition']=V3(p); X['m_LocalRotation']=dict(zip('xyzw',map(float,r))); X['m_LocalScale']=V3(s); X['m_Father']=P(father or bp); X['m_Children']=[]
        add('GameObject',g,G); add('Transform',t,X)
        if not father: kids.append(P(t))
        return t,G
    G_={}; nm_=lambda b:'%s_%d'%(b['name'],b['id']); ch_={}
    for b in SK:
        m=b['abs'].astype(np.float64); n=nm_(b); par=bid.get(b['raw'][1]); tl=b['name'].startswith('TLPCN') and n in pcs
        if tl: m=np.eye(4)                                    # suit la main par contrainte
        elif par is not None and (not flat or par['name'].startswith('TLPCN')): m=np.linalg.inv(par['abs'].astype(np.float64))@m
        sc=np.linalg.norm(m[:3,:3],axis=0); fa=pid(seed,'tf',nm_(par)) if par is not None and not flat else None
        bt[b['id']],G_[n]=bone(n,m[:3,3],quat(m[:3,:3]/sc),sc,fa)
        if fa: ch_.setdefault(fa,[]).append(P(bt[b['id']]))
    for t,c in ch_.items(): new[t][1]['m_Children']=c
    bone('UNITY_DUMMY_BONE_100000',(0,0,0),(0,0,0,1))
    for n,k in pcs.items():                       # contraintes d'attache des armes
        if n not in G_: log('  contrainte absente du squelette PS3 :',n); continue
        X=copy.deepcopy(R[k]); q=pid(seed,'pc',n); G_[n]['m_Component'].append({'component':P(q)}); X['m_GameObject']=P(pid(seed,'go',n))
        for z in X['m_Sources']:
            sn=go(z['sourceTransform']['m_PathID'])['m_Name']; z['sourceTransform']=P(pid(seed,'tf',sn)); assert sn in G_,sn
        new[q]=(O[k],X)
    miss=[b['name'] for b in SK if b['name'].startswith('TLPCN') and '%s_%d'%(b['name'],b['id']) not in pcs]
    if miss: log('  TLPCN sans contrainte :',miss)
    # materiaux
    mm={}
    for m in MT:
        c0=m['base'][0]; nt=len(m['tex']); face=m['name'].split('_')[0]
        if nt==2 and not m['tn'][1][0].startswith('LIGHT'): nt=1
        cand=[d for d in DM if d['cls']==(c0,nt)]; assert cand,(m['name'],c0,nt)
        ch=code[:4]; f=face if face in('FACE','FACE2','EYE') else None
        cand.sort(key=lambda d:(d['char']!=ch,c0==2 and '_Use_FOG' not in d['t']['m_ValidKeywords'],(not d['name'].startswith('FACE')) if f in('FACE','FACE2') else d['name'].startswith('FACE'),bool(f) and d['name'].split('_')[0]!=f))
        d=cand[0]; t=copy.deepcopy(d['t']); t['m_Name']='%s_%d'%(m['name'],m['id']); t['m_Shader']=P(d['shader'][1],fid(d['shader'][0]))
        for a,c in t['m_SavedProperties']['m_TexEnvs']:
            e=d['tex'][a]; c['m_Texture']=P(0) if not e[1] else P(e[1],fid(e[0])) if a.startswith('_Sample') else None
            if a=='_BaseMap': r=texref[m['tn'][0][0]]; c['m_Texture']=P(r[1],fid(r[0]))
            elif a=='_MLTMap' and nt==2: r=texref[m['tn'][1][0]]; c['m_Texture']=P(r[1],fid(r[0]))
            assert c['m_Texture'] is not None,a
        mm[m['id']]=add('Material',pid(seed,'mat',m['id']),t); m['donor']=(d['char'],d['name'])
    # maillages
    mk=[]
    for m in M:
        name='%s_%d_%d_Shape'%(m['name'],m['mesh'],m['sub']); T=tris(m); Po=m['P'].astype(np.float64); fl=m['flags']&0xf00
        shp=[q for q in Q if q['mesh']==m['mesh'] and q['sub']==m['sub']]; re_=None
        if fl!=0x100:                        # visage : on garde le maillage du remaster s'il est identique
            ps_=set(map(tuple,m['P'].round(2).tolist()))
            for n2,(k2,me2,v2) in basemesh.items():
                if n2.startswith(m['name']+'_') and set(map(tuple,v2[0].round(2).tolist()))==ps_ and len(me2['m_Shapes']['channels'])==len(shp): re_=(k2,me2)
        if re_:
            X=copy.deepcopy(re_[1]); X['m_Name']=name; ch=[]
            for c,q in zip(X['m_Shapes']['channels'],shp):
                assert ('_%d_'%q['id']) in c['name'],(c['name'],q['id']); c['name']='F_%s_%d_%d_Shape_%d'%(q['name'],q['id'],q['sub'],q['id']); c['nameHash']=zlib.crc32(c['name'].encode())
            bl=[m['node']]; lo=np.array([X['m_LocalAABB']['m_Center'][a]-X['m_LocalAABB']['m_Extent'][a] for a in 'xyz']); hi=np.array([X['m_LocalAABB']['m_Center'][a]+X['m_LocalAABB']['m_Extent'][a] for a in 'xyz'])
        else:
            X=copy.deepcopy(tpl_m); X['m_Name']=name; N=m['N'].astype(np.float64)
            if fl==0x100:
                use=sorted({int(x) for k in range(4) for x in m['BI'][:,k][m['W'][:,k]>0]}); ix={x:i for i,x in enumerate(use)}; bl=[int(m['pal'][x]) for x in use]
                BI=np.vectorize(lambda x:ix.get(x,0))(m['BI']); W=np.clip(m['W'],0,1); BI=np.where(W>0,BI,0); od=np.argsort(-W,axis=1,kind='stable'); W=np.take_along_axis(W,od,1); BI=np.take_along_axis(BI,od,1); W=W/W.sum(1,keepdims=True)
                k=2 if (W[:,2:]==0).all() else 4; W=W[:,:k];BI=BI[:,:k]
            else: bl=[m['node']]; W=None; BI=np.zeros((len(Po),1),int)
            uvs=[np.stack([x[:,0],1-x[:,1]],1) for x in m['uv']][:2]
            if not uvs: uvs=[np.zeros((len(Po),2),np.float32)]
            X['m_VertexData']=make_vd(m['P'],m['N'],uvs,m['col'],W,BI,T); X['m_IndexBuffer']=list(T.astype('<u2').tobytes()); lo,hi=Po[T].reshape(-1,3).min(0),Po[T].reshape(-1,3).max(0)
            X['m_IndexBuffer']=bytes(X['m_IndexBuffer']) if isinstance(tpl_m['m_IndexBuffer'],bytes) else X['m_IndexBuffer']
            X['m_SubMeshes']=[dict(firstByte=0,indexCount=T.size,topology=0,baseVertex=0,firstVertex=0,vertexCount=len(Po),localAABB=aabb(lo,hi))]; X['m_LocalAABB']=aabb(lo,hi)
            X['m_BindPose']=[]; X['m_BonesAABB']=[]; X['m_BoneNameHashes']=[]
            for i,b in enumerate(bl):
                I_=bid[b]['inv'].T.astype(np.float64); X['m_BindPose'].append({'e%d%d'%(r,c):float(I_[r,c]) for r in range(4) for c in range(4)}); X['m_BoneNameHashes'].append(zlib.crc32(('BoneParent/%s_%d'%(bid[b]['name'],b)).encode()))
                sel=((BI==i)&(W>0)).any(1) if W is not None else np.ones(len(Po),bool); L=Po[sel]@I_[:3,:3].T+I_[:3,3]; X['m_BonesAABB'].append(dict(m_Min=V3(L.min(0)),m_Max=V3(L.max(0))))
            sh=dict(vertices=[],shapes=[],channels=[],fullWeights=[])
            for q in shp:
                a=q['a']; nz=np.nonzero(np.abs(a).max(1)>0)[0]; nn='F_%s_%d_%d_Shape_%d'%(q['name'],q['id'],q['sub'],q['id'])
                sh['channels'].append(dict(name=nn,nameHash=zlib.crc32(nn.encode()),frameIndex=len(sh['shapes']),frameCount=1)); sh['shapes'].append(dict(firstVertex=len(sh['vertices']),vertexCount=len(nz),hasNormals=True,hasTangents=False)); sh['fullWeights'].append(100.0)
                for i in nz: sh['vertices'].append(dict(vertex=V3(a[i,:3]),normal=V3(a[i,3:]),tangent=V3((0,0,0)),index=int(i)))
            X['m_Shapes']=sh
        # os racine : celui qui porte le plus de sommets
        if len(bl)>1: w_=np.array([W[BI==i].sum() for i in range(len(bl))]); rb=bl[int(w_.argmax())]
        else: rb=bl[0]
        X['m_RootBoneNameHash']=zlib.crc32(('BoneParent/%s_%d'%(bid[rb]['name'],rb)).encode()) if not re_ else X['m_RootBoneNameHash']
        me=add('Mesh',pid(seed,'mesh',name),X); g=pid(seed,'go',name); t=pid(seed,'tf',name); s=pid(seed,'smr',name)
        Gm=copy.deepcopy(tpl_g); Gm['m_Name']=name; Gm['m_Component']=[{'component':P(t)},{'component':P(s)}]; Tm=copy.deepcopy(tpl_t); Tm['m_GameObject']=P(g); Tm['m_Father']=P(root); Tm['m_Children']=[]
        Sm=copy.deepcopy(tpl_s); I_=bid[rb]['inv'].T.astype(np.float64); C=np.array([[x,y,z] for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])])@I_[:3,:3].T+I_[:3,3]
        Sm.update(m_GameObject=P(g),m_Enabled=True,m_Materials=[P(mm[m['mat']])],m_Mesh=P(me),m_Bones=[P(bt[b]) for b in bl],m_RootBone=P(bt[rb]),m_BlendShapeWeights=[0.0]*len(X['m_Shapes']['channels']),m_AABB=aabb(C.min(0),C.max(0)),m_DirtyAABB=False)
        add('GameObject',g,Gm); add('Transform',t,Tm); add('SkinnedMeshRenderer',s,Sm); mk.append(P(t)); m['src']='remaster' if re_ else 'PS3'
        log('  %-34s %5d sommets %2d os  %-24s <- %s  [%s]'%(name,len(Po),len(bl),[x['name'] for x in MT if x['id']==m['mat']][0],[x['donor'] for x in MT if x['id']==m['mat']][0][1],m['src']))
    # objets conserves : racine, BoneParent, AssetBundle
    keep={root,bp,R[root]['m_GameObject']['m_PathID'],R[bp]['m_GameObject']['m_PathID']}|set(u_.of('AssetBundle'))
    rn=go(root)['m_Name']; go(root)['m_Name']=code if rn.isupper() else code.lower()
    if flat: R[root]['m_Children']=mk+[P(bp)]; R[bp]['m_Children']=kids
    else: R[root]['m_Children']=mk+kids
    ab=u_.of('AssetBundle')[0]
    readers={}
    for p,(o,d) in new.items():
        n=copy.copy(o); n.path_id=p; readers[p]=n
    for k in list(O):
        if k not in keep: del O[k]
    for p,n in readers.items(): assert p not in O; O[p]=n; n.save_typetree(new[p][1])
    for k in ({root,bp}|{R[root]['m_GameObject']['m_PathID']}): O[k].save_typetree(R[k])
    used=set()
    def walk(x):
        if isinstance(x,dict):
            if set(x)=={'m_FileID','m_PathID'}:
                if x['m_FileID'] and x['m_PathID']: used.add((x['m_FileID'],x['m_PathID']))
            else: [walk(v) for v in x.values()]
        elif isinstance(x,(list,tuple)): [walk(v) for v in x]
    for p,(o,d) in new.items():
        if o.type.name=='Material': walk(d)
    X=R[ab]; X['m_PreloadTable']=[P(b,a) for a,b in sorted(used)]+[P(k) for k in sorted(O) if k!=ab]
    for _,c in X['m_Container']: c['preloadIndex']=0; c['preloadSize']=len(X['m_PreloadTable'])
    O[ab].save_typetree(X)
    return u_.b.save(packer='lz4')
