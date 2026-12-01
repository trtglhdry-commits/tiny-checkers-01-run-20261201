# Tiny checkers: negamax + alpha-beta, iterative deepening, fixed node budget.
# Stdlib only, deterministic (no clock): same position always gets same move.
import json,os,sys,urllib.request as u
F="abcdefgh"
D=[(-1,-1),(1,-1),(-1,1),(1,1)]
N=0;T={};H={};K={}
NB=16000
class X(Exception):pass
def post(p,b):
 q=u.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with u.urlopen(q) as r:return json.load(r)
 except Exception as e:sys.exit(f"{p}:{e}")
def sq(i):
 r=i//4;return F[2*(i%4)+r%2]+str(r+1)
def ix(s):
 f=F.index(s[0]);r=int(s[1])-1;return r*4+(f//2 if r%2==0 else (f-1)//2)
def nb(i,df,dr):
 r=i//4;f=2*(i%4)+r%2;f+=df;r+=dr
 if 0<=f<8 and 0<=r<8:return r*4+(f//2 if r%2==0 else (f-1)//2)
G=[[(nb(i,a,b),nb(i,2*a,2*b))for a,b in D]for i in range(32)]
def jp(b,i,p,pa,ca):
 o=[]
 for j,k in G[i]:
  if k is None or p.islower() and (k//4-i//4)!=(2 if p=='b' else -2):continue
  if b[j]=='.' or b[j].lower()==p.lower() or b[k]!='.' or j in ca:continue
  n=list(b);n[i]='.';n[j]='.';n[k]=p;n=''.join(n)
  if p.islower() and k//4==(7 if p=='b' else 0):o.append((pa+(k,),ca+(j,)))
  else:
   r=jp(n,k,p,pa+(k,),ca+(j,));o+=r if r else [(pa+(k,),ca+(j,))]
 return o
def gen(b,s):
 c=[]
 for i,p in enumerate(b):
  if p!='.' and p.lower()==s:c+=jp(b,i,p,(i,),())
 if c:return c
 q=[]
 for i,p in enumerate(b):
  if p!='.' and p.lower()==s:
   for j,k in G[i]:
    if j is not None and b[j]=='.' and (p.isupper() or (j//4-i//4)==(1 if s=='b' else -1)):q.append(((i,j),()))
 return q
def ap(b,m):
 q=list(b);v=q[m[0][0]];q[m[0][0]]='.'
 for c in m[1]:q[c]='.'
 q[m[0][-1]]=v.upper() if v.islower() and m[0][-1]//4==(7 if v=='b' else 0) else v
 return ''.join(q)
def ev(b,s):
 t=0;n=0
 for i,p in enumerate(b):
  if p!='.':
   n+=1;r=i//4;f=2*(i%4)+r%2
   v=100 if p.islower() else 280
   a=(r*5 if p=='b' else (7-r)*5 if p=='w' else 0)+(6 if 2<r<5 and 2<f<5 else 0)+(4 if (p=='b' and r==0) or (p=='w' and r==7) else 0)
   t+=(v+a) if p.lower()=='b' else -(v+a)
 return (t*(172-3*n)//100) if s=='b' else -(t*(172-3*n)//100)
def ng(b,s,d,a,be):
 global N;N+=1
 if N>NB:raise X
 k=(b,s,d)
 if k in T:return T[k]
 m=gen(b,s)
 if not m:return -9999+d
 if d<=0 and not m[0][1]:return ev(b,s)
 o=a
 for x in sorted(m,key=lambda z:(-len(z[1]),z!=K.get(d),-H.get((z[0][0],z[0][-1]),0))):
  v=-ng(ap(b,x),'w' if s=='b' else 'b',d-1 if d else 0,-be,-a)
  if v>a:a=v
  if a>=be:K[d]=x;H[(x[0][0],x[0][-1])]=H.get((x[0][0],x[0][-1]),0)+d*d;return a
 if a>o:
  if len(T)>20000:T.clear()
  T[k]=a
 return a
def tomv(mv):
 p=[ix(mv[i:i+2]) for i in range(0,len(mv),2)];ca=[]
 for a,z in zip(p,p[1:]):
  if abs(z//4-a//4)==2:
   ra=a//4;fa=2*(a%4)+ra%2;rz=z//4;fz=2*(z%4)+rz%2
   ca.append(nb(a,(fz>fa)-(fz<fa),(rz>ra)-(rz<ra)))
 return (tuple(p),tuple(ca))
def ch(pos,legal):
 global N
 T.clear();H.clear();K.clear()
 b=pos.split()[0];s=b[ix(legal[0][:2])].lower()
 ms=[(tomv(mv),mv) for mv in legal];best=ms[0][1]
 N=0
 for d in range(1,10):
  try:
   bv=-10**9;bb=best
   for m,mv in sorted(ms,key=lambda z:(z[1]!=best,-len(z[0][1]),-H.get((z[0][0][0],z[0][0][-1]),0))):
    v=-ng(ap(b,m),'w' if s=='b' else 'b',d-1,-10**9,-bv)
    if v>bv:bv=v;bb=mv
   best=bb
  except X:break
 return best
if __name__=='__main__':
 E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
 while True:
  g=post('/game',{})
  if g['status']=='done':break
  while g['status']=='your_move':
   g=post('/move',{'game':g['game'],'move':ch(g['position'],g['legal_moves'])})
  print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
 print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
