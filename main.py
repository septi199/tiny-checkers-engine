import json,os,sys,urllib.request as u
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit(1)
F="abcdefgh"
def post(p,b):
 q=u.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with u.urlopen(q) as r:return json.load(r)
 except Exception as e:sys.exit(f"{p} {e}")
def sq(r,f):
 return r*4+(f>>1) if 0<=r<8 and 0<=f<8 and (f+r)%2==0 else -1
JM=[]
for i in range(32):
 r=i>>2;f=(i&3)*2+(r&1)
 JM.append(tuple((sq(r+a,f+b),sq(r+2*a,f+2*b)) for a,b in((1,1),(1,-1),(-1,1),(-1,-1))))
def jm(B,i,p,path,caps,out):
 f=0
 ds=range(4) if abs(p)==2 else (0,1) if p>0 else (2,3)
 for d in ds:
  n,l=JM[i][d]
  if n>=0 and l>=0 and B[n] and B[n]*p<0 and B[l]==0:
   q=B[n];B[n]=0;B[i]=0;B[l]=p
   if(p==1 and l>=28)or(p==-1 and l<4):out.append((path+(l,),caps+(n,)))
   else:jm(B,l,p,path+(l,),caps+(n,),out)
   B[n]=q;B[i]=p;B[l]=0;f=1
 if not f and caps:out.append((path,caps))
def gen(B,s):
 o=[]
 for i,p in enumerate(B):
  if p*s>0:jm(B,i,p,(i,),(),o)
 if o:return o
 for i,p in enumerate(B):
  if p*s>0:
   for d in(range(4) if abs(p)==2 else(0,1)if s>0 else(2,3)):
    n=JM[i][d][0]
    if n>=0 and B[n]==0:o.append(((i,n),()))
 return o
def ev(B,s):
 v=0
 for i,p in enumerate(B):
  if p==1:
   v+=100+5*(i>>2)
   if i<4:v+=8
  elif p==2:v+=200
  elif p==-1:
   v-=100+5*(7-(i>>2))
   if i>=28:v-=8
  elif p==-2:v-=200
 return v*s
def do(B,m):
 p=B[m[0][0]];B[m[0][0]]=0;r=[]
 for c in m[1]:r.append((c,B[c]));B[c]=0
 t=m[0][-1]
 B[t]=2*(1 if p>0 else -1) if abs(p)==1 and((p>0 and t>=28)or(p<0 and t<4)) else p
 return p,r
def undo(B,m,p,r):
 B[m[0][-1]]=0;B[m[0][0]]=p
 for c,v in r:B[c]=v
N=[0];TT={};BD=45000
def qs(B,s,a,b,pl):
 N[0]+=1
 if N[0]>BD:raise TimeoutError
 v=ev(B,s)
 if v>=b:return b
 if v>a:a=v
 if pl>20:return a
 c=[]
 for i,p in enumerate(B):
  if p*s>0:jm(B,i,p,(i,),(),c)
 for m in c:
  p,r=do(B,m);v=-qs(B,-s,-b,-a,pl+1);undo(B,m,p,r)
  if v>=b:return b
  if v>a:a=v
 return a
def sr(B,s,d,a,b,pl):
 N[0]+=1
 if N[0]>BD:raise TimeoutError
 k=(bytes([x&7 for x in B]),s);e=TT.get(k)
 if e and e[0]>=d:
  if e[3]==0:return e[1]
  if e[3]==1 and e[1]>=b:return e[1]
  if e[3]==2 and e[1]<=a:return e[1]
 if d<=0:return qs(B,s,a,b,pl)
 mv=gen(B,s)
 if not mv:return -99999+pl
 mv.sort(key=lambda m:-len(m[1]))
 if e and e[2] in mv:mv.remove(e[2]);mv.insert(0,e[2])
 ao=a;bv=-99999;bs=None
 for m in mv:
  p,r=do(B,m);v=-sr(B,-s,d-1,-b,-a,pl+1);undo(B,m,p,r)
  if v>bv:bv=v;bs=m
  if v>a:a=v
  if a>=b:break
 TT[k]=(d,bv,bs,2 if bv<=ao else 1 if bv>=b else 0)
 return bv
def choose(pos,legal):
 t=pos.split();B=[0]*32
 for i,ch in enumerate(t[0]):B[i]={'b':1,'B':2,'w':-1,'W':-2}.get(ch,0)
 s=1 if t[1]=='b' else -1
 mv=gen(B,s)
 if not mv:return legal[0]
 N[0]=0;TT.clear();best=mv[0]
 try:
  for d in range(1,13):
   cb=mv[0];cv=-99999
   for m in mv:
    p,r=do(B,m);v=-sr(B,-s,d-1,-99999,99999,1);undo(B,m,p,r)
    if v>cv:cv=v;cb=m
   best=cb
 except TimeoutError:pass
 r=''.join(F[(x&3)*2+((x>>2)&1)]+str((x>>2)+1) for x in best[0])
 return r if r in legal else legal[0]
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
