# tiny-checkers: 8x8 English draughts engine (Python 3.13 stdlib only).
# Iterative-deepening alpha-beta negamax under a FIXED node budget
# (35700 - 1050 * pieces, never a clock, so replays are deterministic),
# with a transposition table, killer moves, and capture-only quiescence
# (qdepth -12, depth cap 15). Eval: man 100 / king 175 + piece-square.
# Plays the house ladder over MAKEFUN_ENV_URL (POST /game, /move).
import json,os,sys,http.client
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit(1)
h=U.split(":");C=http.client.HTTPConnection(h[1][2:],int(h[2]))
def post(p,b):
 C.request("POST",p,json.dumps(b),{"content-type":"application/json"})
 r=C.getresponse();d=json.load(r)
 if r.status!=200:sys.exit(f"{p} {r.status} {d}")
 return d
F="abcdefgh"
N=[[] for _ in range(32)];J=[[] for _ in range(32)]
for s in range(32):
 r,k=s>>2,s&3;f=(k<<1)|(r&1)
 for df,dr in((1,1),(-1,1),(1,-1),(-1,-1)):
  f2,r2=f+df,r+dr
  if 0<=f2<8 and 0<=r2<8:
   t=r2*4+(f2>>1);N[s].append((t,dr))
   f3,r3=f+2*df,r+2*dr
   if 0<=f3<8 and 0<=r3<8:J[s].append((t,r3*4+(f3>>1),dr))
PM=[6,2,5,9,14,20,30,0]
KR=[0,4,8,10,10,8,4,0]
T=[[0]*32 for _ in range(5)]
for i in range(32):
 c=((i&3)<<1)|((i>>2)&1);T[1][i]=100+PM[i>>2];T[2][i]=175+KR[i>>2]+2*min(c,7-c);T[3][i]=-100-PM[7-(i>>2)];T[4][i]=-175-KR[7-(i>>2)]-2*min(c,7-c)
TT={};Z=[0,6000];KI=[[0,0] for _ in range(32)]
class Out(Exception):pass
def dfs(b,s,path,capd,out,side):
 p=b[s];mv=False
 for m,t,dr in J[s]:
  q=b[m]
  if q and ((q-1)>>1)!=side and b[t]==0 and (p%2==0 or (dr==1)==(side==0)):
   if p%2 and ((side==0 and t>=28) or (side==1 and t<4)):
    out.append((tuple(path+[t]),tuple(capd+[m])));mv=True;continue
   b[m]=0;b[s]=0;b[t]=p;mv=True
   dfs(b,t,path+[t],capd+[m],out,side)
   b[m]=q;b[s]=p;b[t]=0
 if not mv and len(path)>1:out.append((tuple(path),tuple(capd)))
def gen(b,side):
 cap=[]
 for s,p in enumerate(b):
  if p and ((p-1)>>1)==side:
   for m,t,dr in J[s]:
    q=b[m]
    if q and ((q-1)>>1)!=side and b[t]==0 and (p%2==0 or (dr==1)==(side==0)):
     dfs(b,s,[s],[],cap,side);break
 if cap:return cap
 o=[]
 for s,p in enumerate(b):
  if p and ((p-1)>>1)==side:
   for t,dr in N[s]:
    if b[t]==0 and (p%2==0 or (dr==1)==(side==0)):o.append(((s,t),()))
 return o
def apply(b,mv):
 path,capd=mv;nb=b[:];p=nb[path[0]];nb[path[0]]=0
 for c in capd:nb[c]=0
 if p==1 and path[-1]>=28:p=2
 if p==3 and path[-1]<4:p=4
 nb[path[-1]]=p;return nb
def ev(b):return sum(T[p][i] for i,p in enumerate(b) if p)
def srch(b,side,d,al,be,ply):
 Z[0]+=1
 if Z[0]>Z[1]:raise Out
 if d<=-12:return ev(b) if side==0 else -ev(b)
 k=(bytes(b),side) if d>0 else None;e=TT.get(k) if k else None
 if e and e[0]>=d:
  if e[1]==0:return e[2]
  if e[1]==1 and e[2]>=be:return e[2]
  if e[1]==2 and e[2]<=al:return e[2]
 mv=gen(b,side)
 if not mv:return -9999+ply
 if d<=0 and not mv[0][1]:return ev(b) if side==0 else -ev(b)
 tm=e[3] if e else None
 def sc(m):
  s=100000 if m==tm else 0
  for c in m[1]:s+=100 if b[c]%2 else 175
  p=b[m[0][0]]
  if (p==1 and m[0][-1]>=28) or (p==3 and m[0][-1]<4):s+=400
  if m==KI[ply][0]:s+=800
  elif m==KI[ply][1]:s+=700
  return -s
 mv.sort(key=sc)
 best=-9**9;bm=None;fl=2
 for m in mv:
  v=-srch(apply(b,m),1-side,d-1,-be,-al,ply+1)
  if v>best:best=v;bm=m
  if v>al:al=v;fl=0
  if al>=be:
   fl=1
   if not m[1]:
    if KI[ply][0]!=m:KI[ply][1]=KI[ply][0];KI[ply][0]=m
   break
 if k:TT[k]=(d,fl,best,bm)
 return best
def mstr(m):return "".join(F[((i&3)<<1)|((i>>2)&1)]+str((i>>2)+1) for i in m[0])
def choose(pos,legal,side):
 f=pos.split();b=[".bBwW".index(c) for c in f[0]];ncp=int(f[2])
 mm={}
 for m in gen(b,side):mm[mstr(m)]=m
 cs=[mm[s] for s in legal if s in mm]
 if len(cs)!=len(legal):return legal[0]
 if len(cs)==1:return legal[0]
 Z[1]=35700-1050*sum(1 for x in b if x)
 Z[0]=0;best=cs[0];bv=-9**9;vals={}
 for d in range(1,15):
  try:
   bv=-9**9;bb=best;vv={}
   for m in cs:
    v=-srch(apply(b,m),1-side,d-1,-9**9,9**9,1)
    vv[m]=v
    if v>bv:bv=v;bb=m
   best=bb;vals=vv
  except Out:break
 if ncp>=30 and vals and (ev(b) if side==0 else -ev(b))>50:
  bn=-1;bm2=best
  for m,v in vals.items():
   if v>=bv-40:
    p=b[m[0][0]];s2=1000 if m[1] else 0
    if (p==1 and m[0][-1]>=28) or (p==3 and m[0][-1]<4):s2+=500
    if s2>bn:bn=s2;bm2=m
  best=bm2
 return mstr(best)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  mv=choose(g["position"],g["legal_moves"],0 if g["position"].split()[1]=="b" else 1)
  g=post("/move",{"game":g["game"],"move":mv})

