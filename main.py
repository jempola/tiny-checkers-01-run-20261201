# tiny-checkers: alpha-beta negamax, fixed node budget, man 100/king 175.
import json,os,sys,http.client
U=os.getenv("MAKEFUN_ENV_URL") or sys.exit(1)
h=U.split(":");C=http.client.HTTPConnection(h[1][2:],int(h[2]))
def post(p,b):
 C.request("POST",p,json.dumps(b),{"content-type":"application/json"})
 r=C.getresponse();d=json.load(r)
 if r.status!=200:sys.exit(f"{p} {r.status} {d}")
 return d
F="abcdefgh"
R=range(32);N=[[]for _ in R];J=[[]for _ in R];SQ=[]
for s in R:
 r,k=s>>2,s&3;f=(k<<1)|(r&1);SQ.append(F[f]+str(r+1))
 for df,dr in((1,1),(-1,1),(1,-1),(-1,-1)):
  f2,r2=f+df,r+dr
  if 0<=f2<8 and 0<=r2<8:
   t=r2*4+(f2>>1);N[s].append((t,dr))
   f3,r3=f+2*df,r+2*dr
   if 0<=f3<8 and 0<=r3<8:J[s].append((t,r3*4+(f3>>1),dr))
PM=[6,2,5,9,14,20,30,0]
KR=[0,4,8,10,10,8,4,0]
T=[[0]*32 for _ in range(5)]
for i in R:
 r=i>>2;c=((i&3)<<1)|(r&1);T[1][i]=100+PM[r];T[2][i]=175+KR[r]+2*min(c,7-c);T[3][i]=-100-PM[7-r];T[4][i]=-175-KR[7-r]-2*min(c,7-c)
TT={};Z=[0,6000];KI=[[0,0]for _ in R]
class Out(Exception):pass
def pr(p,t):return(p==1 and t>=28)or(p==3 and t<4)
def ok(p,dr,s):return p%2==0 or(dr==1)==(s==0)
def dfs(b,s,path,capd,out,side):
 p=b[s];mv=False
 for m,t,dr in J[s]:
  q=b[m]
  if q and((q-1)>>1)!=side and b[t]==0 and ok(p,dr,side):
   if pr(p,t):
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
    if q and((q-1)>>1)!=side and b[t]==0 and ok(p,dr,side):
     dfs(b,s,[s],[],cap,side);break
 if cap:return cap
 o=[]
 for s,p in enumerate(b):
  if p and ((p-1)>>1)==side:
   for t,dr in N[s]:
    if b[t]==0 and ok(p,dr,side):o.append(((s,t),()))
 return o
def apply(b,mv):
 path,capd=mv;nb=b[:];a=path[0];p=nb[a];nb[a]=0
 for c in capd:nb[c]=0
 if pr(p,path[-1]):p+=1
 nb[path[-1]]=p;return nb
def ev(b):return sum(T[p][i] for i,p in enumerate(b) if p)
def srch(b,side,d,al,be,ply):
 Z[0]+=1
 if Z[0]>Z[1]:raise Out
 if d<=-12:return ev(b) if side==0 else -ev(b)
 k=(bytes(b),side) if d>0 else None;e=TT.get(k) if k else None
 if e and e[0]>=d and(e[1]==0 or e[1]==1 and e[2]>=be or e[1]==2 and e[2]<=al):return e[2]
 mv=gen(b,side)
 if not mv:return -9999+ply
 if d<=0 and not mv[0][1]:return ev(b) if side==0 else -ev(b)
 tm=e[3] if e else None
 def sc(m):
  s=100000*(m==tm)
  for c in m[1]:s+=100+75*(b[c]%2==0)
  if pr(b[m[0][0]],m[0][-1]):s+=400
  s+=800*(m==KI[ply][0])+700*(m==KI[ply][1])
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
def mstr(m):return "".join(SQ[i] for i in m[0])
def choose(pos,legal,side):
 f=pos.split();b=[".bBwW".index(c) for c in f[0]];ncp=int(f[2])
 mm={}
 for m in gen(b,side):mm[mstr(m)]=m
 cs=[mm[s] for s in legal if s in mm]
 if len(cs)==1 or len(cs)!=len(legal):return legal[0]
 Z[1]=35700-1050*sum(map(bool,b))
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
    p=b[m[0][0]];s2=1000*bool(m[1])
    if pr(p,m[0][-1]):s2+=500
    if s2>bn:bn=s2;bm2=m
  best=bm2
 return mstr(best)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  p=g["position"];mv=choose(p,g["legal_moves"],0 if p.split()[1]=="b" else 1)
  g=post("/move",{"game":g["game"],"move":mv})

