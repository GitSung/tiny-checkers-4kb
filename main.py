import os,json,urllib.request as U
U_=os.environ["MAKEFUN_ENV_URL"].rstrip("/")
def post(p,d):
 r=U.Request(U_+p,data=json.dumps(d).encode(),headers={"Content-Type":"application/json"})
 return json.loads(U.urlopen(r,timeout=30).read())
# board: 32 dark squares, index=rank*4+k, rank0=rank1; file=2k+(rank%2)
def sq(i):
 r=i//4;return "abcdefgh"[2*(i%4)+r%2]+str(r+1)
NB=[[] for _ in range(32)]
for i in range(32):
 r=i//4;f=2*(i%4)+r%2
 for dr,df in ((1,-1),(1,1),(-1,-1),(-1,1)):
  r2,f2=r+dr,f+df
  if 0<=r2<8 and 0<=f2<8:NB[i].append((dr,r2*4+(f2-r2%2)//2))
# piece: 1 black man,2 black king,-1 white man,-2 white king; side: 1 black to move
def caps(b,i,p,path,out):
 r=i//4;dirs=(1,) if p==1 else (-1,) if p==-1 else (1,-1)
 got=False
 for dr,j in NB[i]:
  if dr not in dirs:continue
  q=b[j]
  if q==0 or (q>0)==(p>0):continue
  r2=j//4;f2=2*(j%4)+r2%2;f=2*(i%4)+r%2
  r3,f3=r2+dr,f2+(f2-f)
  if not(0<=r3<8 and 0<=f3<8):continue
  k=r3*4+(f3-r3%2)//2
  if b[k]:continue
  got=True;b2=b[:];b2[i]=0;b2[j]=0
  np=p
  if p==1 and r3==7:np=2
  if p==-1 and r3==0:np=-2
  b2[k]=np
  if np==p:caps(b2,k,p,path+[k],out)
  else:out.append((path+[k],b2))
 if not got and len(path)>1:out.append((path,b))
def moves(b,s):
 out=[]
 for i in range(32):
  p=b[i]
  if p and (p>0)==(s>0):caps(b,i,p,[i],out)
 if out:return out
 for i in range(32):
  p=b[i]
  if not p or (p>0)!=(s>0):continue
  r=i//4;dirs=(1,) if p==1 else (-1,) if p==-1 else (1,-1)
  for dr,j in NB[i]:
   if dr in dirs and not b[j]:
    b2=b[:];b2[i]=0;np=p
    if p==1 and j//4==7:np=2
    if p==-1 and j//4==0:np=-2
    b2[j]=np;out.append(([i,j],b2))
 return out
PST=[0]*32
for i in range(32):
 r=i//4;f=2*(i%4)+r%2
 PST[i]=r*7+(6-abs(2*f-7))*2+(4 if r==0 else 0)
def ev(b,s):
 t=0
 for i in range(32):
  p=b[i]
  if p==1:t+=100+PST[i]
  elif p==2:t+=290+PST[i]//3
  elif p==-1:t-=100+PST[31-i]
  elif p==-2:t-=290+PST[31-i]//3
 return t*s
TT={};N=[0];BUD=3500
def search(b,s,d,a,be,ply):
 N[0]+=1
 ms=moves(b,s)
 if not ms:return -100000+ply
 if d<=0:
  # quiescence: captures only
  if len(ms[0][0])<3:return ev(b,s)
  d=1
 key=(tuple(b),s,d)
 h=TT.get(key)
 if h is not None:return h
 best=-10**9
 ms.sort(key=lambda m:-len(m[0]))
 for _,b2 in ms:
  v=-search(b2,-s,d-1,-be,-a,ply+1)
  if v>best:best=v
  if v>a:a=v
  if a>=be:break
  if N[0]>BUD:break
 TT[key]=best
 return best
def pick(b,s,legal):
 ms=moves(b,s)
 if not ms:return legal[0] if legal else None
 N[0]=0;TT.clear()
 best=None;bv=-10**9;a=-10**9
 ms.sort(key=lambda m:-len(m[0]))
 for path,b2 in ms:
  v=-search(b2,-s,7,-10**9,-a,1) if len(ms)>1 else 0
  if v>bv:bv=v;best=path
  if v>a:a=v
  if N[0]>BUD:break
 mv="".join(sq(i) for i in best)
 return mv if mv in legal else (legal[0] if legal else mv)
while True:
 g=post("/game",{})
 if g.get("status")=="done":break
 while g.get("status")=="your_move":
  pos=g["position"].split()
  b=[{"b":1,"B":2,"w":-1,"W":-2}.get(c,0) for c in pos[0]]
  s=1 if pos[1]=="b" else -1
  mv=pick(b,s,g.get("legal_moves") or [])
  try:g=post("/move",{"game":g["game"],"move":mv})
  except Exception:
   g=post("/game",{})
