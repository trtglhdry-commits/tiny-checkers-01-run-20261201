import json,os,sys,urllib.request as u
N=0;T={};H={};K={}
NB=32000
M=2**64-1
NH=0x7F7F7F7F7F7F7F7F
NA=NH<<1
L14=0x3F3F3F3F3F3F3F3F
L18=L14<<2
PRB=0xFF<<56
PRW=0xFF
FWD=(((7,NH,14,L14),(9,NA,18,L18)),((-7,NA,-14,L18),(-9,NH,-18,L14)))
ALL4=FWD[0]+FWD[1]
P=[5*(s//8)+(6 if s in(27,28,35,36)else 0)+(4 if s//8==0 else 0)+(10 if s//8==6 else 0) for s in range(64)]
C=[6 if s in(27,28,35,36)else 0 for s in range(64)]
class X(Exception):pass
def post(p,b):
 q=u.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with u.urlopen(q) as r:return json.load(r)
 except Exception as e:sys.exit(e)
def ix(s):
 r=int(s[1])-1;f=ord(s[0])-97;return r*4+(f-r%2)//2
def b64(i):
 r=i//4;return r*8+2*(i%4)+r%2
def parse(bs):
 r=[0,0,0,0]
 for i,p in enumerate(bs):
  if p!='.':r['bBwW'.index(p)]|=1<<b64(i)
 return tuple(r)
def jp(B,bit,king,side,frm,c):
 o=side*2;f=2-o
 en=B[f]|B[f+1]
 emp=M^B[0]^B[1]^B[2]^B[3]
 res=[]
 for ms,mm,ls,lm in(ALL4 if king else FWD[side]):
  mid=((bit<<ms)&mm) if ms>0 else ((bit>>-ms)&mm)
  if not mid&en:continue
  land=((bit<<ls)&lm) if ls>0 else ((bit>>-ls)&lm)
  if not land&emp:continue
  A=list(B)
  A[f]&=~mid;A[f+1]&=~mid
  pr=False
  if bit&B[o]:
   A[o]&=~bit
   if land&(PRB if side==0 else PRW):A[o+1]|=land;pr=True
   else:A[o]|=land
  else:A[o+1]&=~bit;A[o+1]|=land
  to=land.bit_length()-1
  if pr:res.append((frm,to,c|mid))
  else:
   r=jp(tuple(A),land,king,side,frm,c|mid)
   res+=r if r else[(frm,to,c|mid)]
 return res
def capfrom(bits,ms,mm,ls,lm,en,emp):
 mid=((bits<<ms)&mm) if ms>0 else ((bits>>-ms)&mm)
 mid&=en
 land=((mid<<ms)&lm) if ms>0 else ((mid>>-ms)&lm)
 land&=emp
 return(land>>ls) if ls>0 else(land<<-ls)
def gen(B,side):
 o=side*2;om=B[o];ok=B[o+1];em=B[2-o];ek=B[3-o]
 en=em|ek;emp=M^B[0]^B[1]^B[2]^B[3]
 caps=[];cm=0;ck=0
 for ms,mm,ls,lm in FWD[side]:cm|=capfrom(om,ms,mm,ls,lm,en,emp)
 for ms,mm,ls,lm in ALL4:ck|=capfrom(ok,ms,mm,ls,lm,en,emp)
 while cm:
  l=cm&-cm;cm^=l;caps+=jp(B,l,False,side,l.bit_length()-1,0)
 while ck:
  l=ck&-ck;ck^=l;caps+=jp(B,l,True,side,l.bit_length()-1,0)
 if caps:return caps
 q=[]
 for bits,ds in((om,FWD[side]),(ok,ALL4)):
  for ms,mm,ls,lm in ds:
   d=((bits<<ms)&mm) if ms>0 else ((bits>>-ms)&mm)
   d&=emp
   while d:
    l=d&-d;d^=l;t=l.bit_length()-1
    q.append((t-ms,t,0))
 return q
def ap(B,m,side):
 o=side*2;f=1<<m[0];t=1<<m[1];c=m[2];A=list(B)
 A[2-o]&=~c;A[3-o]&=~c
 if f&A[o]:
  A[o]&=~f
  if t&(PRB if side==0 else PRW):A[o+1]|=t
  else:A[o]|=t
 else:A[o+1]&=~f;A[o+1]|=t
 return tuple(A)
def ev(B,side):
 t=0;n=0
 for b,g,v,A in zip(B,(1,1,-1,-1),(100,280,100,280),(P,C,P,C)):
  while b:
   l=b&-b;b^=l;s=l.bit_length()-1;n+=1
   t+=g*(v+A[s if g>0 else s^56])
 v=t*(172-3*n)//100
 return v if side==0 else -v
def ng(B,side,d,a,be):
 global N;N+=1
 if N>NB:raise X
 k=(B,side,d)
 if k in T:return T[k]
 m=gen(B,side)
 if not m:return -9999+d
 if d<=0 and not m[0][2]:return ev(B,side)
 o=a;Kx=K.get(d)
 for x in sorted(m,key=lambda z:(-z[2].bit_count(),z!=Kx,-H.get(z[0]*64+z[1],0))):
  v=-ng(ap(B,x,side),1-side,d-1 if d else 0,-be,-a)
  if v>a:a=v
  if a>=be:K[d]=x;h=x[0]*64+x[1];H[h]=H.get(h,0)+d*d;return a
 if a>o:
  if len(T)>20000:T.clear()
  T[k]=a
 return a
def tomv(mv):
 p=[b64(ix(mv[i:i+2]))for i in range(0,len(mv),2)];c=0
 for a,z in zip(p,p[1:]):
  if abs(z//8-a//8)==2:c|=1<<(a+z)//2
 return(p[0],p[-1],c)
def ch(pos,legal):
 global N
 T.clear();H.clear();K.clear()
 bs=pos.split()[0]
 B=parse(bs)
 s=bs[ix(legal[0][:2])].lower();side=0 if s=='b' else 1
 ms=[(tomv(mv),mv)for mv in legal];best=ms[0][1]
 N=0
 for d in range(1,10):
  try:
   bv=-1e9;bb=best
   for m,mv in sorted(ms,key=lambda z:(z[1]!=best,-z[0][2].bit_count(),-H.get(z[0][0]*64+z[0][1],0))):
    v=-ng(ap(B,m,side),1-side,d-1,-1e9,-bv)
    if v>bv:bv=v;bb=mv
   best=bb
  except X:break
 return best
if __name__=='__main__':
 E=os.getenv("MAKEFUN_ENV_URL") or sys.exit("no env")
 while 1:
  g=post('/game',{})
  if g['status']=='done':break
  while g['status']=='your_move':g=post('/move',{'game':g['game'],'move':ch(g['position'],g['legal_moves'])})
