typedef unsigned long long u64; typedef unsigned int u32; typedef unsigned char u8;
typedef struct { union { char b[16]; char *p; } u; u64 len, cap; } Str;
typedef struct { char suffix[32]; char target[480]; } Redir;
typedef struct { void (*assign)(Str*, const char*, u64); u32 n, head; u32 hits, pad; Redir r[48]; char ring[64][256]; } Ctx;
static inline __attribute__((always_inline)) int low(int c){ return c>='A'&&c<='Z'?c+32:c; }
static inline __attribute__((always_inline)) void rec(Ctx*c,char tag,const char*s,u64 n){
  u32 i=__atomic_fetch_add(&c->head,1,__ATOMIC_SEQ_CST)&63; volatile char*d=c->ring[i]; u64 k=0; d[0]=0; d[1]=0;
  for(;k<n&&k<250;k++) d[k+1]=s[k]; d[k+1]=0; __atomic_thread_fence(__ATOMIC_SEQ_CST); d[0]=tag;
}
__attribute__((ms_abi,section(".text.start"))) int handler(Str*s,Ctx*c){
  const char*p=s->cap>=16?s->u.p:s->u.b; u64 n=s->len;
  if(n>=2&&p[1]==':'){ rec(c,'A',p,n); return 1; }
  for(u32 i=0;i<c->n;i++){
    const char*x=c->r[i].suffix; u64 m=0; while(x[m]) m++; if(m>n||!m) continue;
    if(low(p[n-1])!=x[m-1]||low(p[n-5])!=x[m-5]) continue;
    u64 k=0; while(k<m&&low(p[n-m+k])==x[k]) k++;
    if(k==m){ u64 t=0; while(c->r[i].target[t]) t++; ((void(__attribute__((ms_abi))*)(Str*,const char*,u64))c->assign)(s,c->r[i].target,t); rec(c,'R',c->r[i].target,t); c->hits++; return 1; }
  }
  return 0;
}
