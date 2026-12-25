# 그림 글자 다시 그리기 (build.py 안에서 exec)
from PIL import Image,ImageDraw,ImageFont
import numpy as np
PROWS=[[r*16+c for c in range(12)] for r in range(8)]+[[0xc,0xd,0xe,0xf,0x2c,0x2d,0x2e,0x2f,0x4c,0x4d,0x4e,0x4f],[0x1c,0x1d,0x1e,0x1f,0x3c,0x3d,0x3e,0x3f,0x5c,0x5d,0x5e,0x5f]]
def t2a(b):
    a=np.zeros((8,8),int)
    for y in range(8):
        for x in range(8): a[y,x]=(b[2*y]>>(7-x)&1)+2*(b[2*y+1]>>(7-x)&1)
    return a
def a2t(a): return bytes(v for y in range(8) for v in (sum((int(a[y,x])&1)<<(7-x) for x in range(8)),sum((int(a[y,x])>>1)<<(7-x) for x in range(8))))
def pic(b): 
    A=np.zeros((80,96),int)
    for y,r in enumerate(PROWS):
        for x,t in enumerate(r): A[y*8:y*8+8,x*8:x*8+8]=t2a(b[t*16:t*16+16])
    return A
def unpic(A,b):
    b=bytearray(b)
    for y,r in enumerate(PROWS):
        for x,t in enumerate(r): b[t*16:t*16+16]=a2t(A[y*8:y*8+8,x*8:x*8+8])
    return bytes(b)
def glyph(c,size,th=120,font='../SeoulHangangEB.ttf'):
    f=ImageFont.truetype(font,size*4); g=Image.new('L',(size*8,size*8),0); ImageDraw.Draw(g).text((size,size),c,font=f,fill=255)
    f1=ImageFont.truetype(font,size); g=Image.new('L',(size*2,size*2),0); ImageDraw.Draw(g).text((size//2,size//3),c,font=f1,fill=255)
    a=np.array(g)>=th; ys,xs=np.where(a); return a[ys.min():ys.max()+1,xs.min():xs.max()+1]
def dil(m):
    p=np.pad(m,1); r=np.zeros_like(p)
    for dy in(-1,0,1):
        for dx in(-1,0,1): r|=np.roll(np.roll(p,dy,0),dx,1)
    return r[1:-1,1:-1]
def erase(A,box,ink=3,edge=0,dirs=((0,1),(0,-1),(1,0),(-1,0))):
    """box 안의 글자(ink)와 테두리(edge)를 지우고 둘레 그림으로 메움"""
    x0,y0,x1,y1=box; H,W=A.shape; M=np.zeros((H,W),bool)
    k=np.zeros((H,W),bool); k[y0:y1+1,x0:x1+1]=A[y0:y1+1,x0:x1+1]==ink
    M=k|(dil(k)&(A==edge)); B=A.copy()
    global LASTM; LASTM=M
    ys,xs=np.where(M)
    for y,x in zip(ys,xs):
        best=None
        for dy,dx in dirs:
            n=1
            while True:
                yy,xx=y+dy*n,x+dx*n
                if not(0<=yy<H and 0<=xx<W): break
                if not M[yy,xx]:
                    if best is None or n<best[0]: best=(n,A[yy,xx])
                    break
                n+=1
        if best: B[y,x]=best[1]
    return B
def draw(A,c,box,size,ink=3,edge=0,**kw):
    g=glyph(c,size,**kw); h,w=g.shape; x0,y0,x1,y1=box
    x=x0+(x1-x0+1-w+1)//2; y=y0+(y1-y0+1-h+1)//2
    m=np.zeros(A.shape,bool); m[y:y+h,x:x+w]=g
    if edge is not None: A[dil(m)]=edge
    A[m]=ink; return (x,y,x+w-1,y+h-1)
HV=((0,1),(0,-1)); VV=((1,0),(-1,0)); DG=((1,1),(-1,-1)); DB=((1,-1),(-1,1))
PIC={
0x28:([(14,33,27,47,'천'),(32,33,46,47,'재'),(50,33,64,47,'지'),(68,33,82,47,'변')],18,HV+VV),
0x29:([(26,33,40,47,'원'),(58,33,72,47,'군')],18,VV),
0x2a:([(24,33,39,47,'봉'),(56,33,71,47,'기')],18,HV+VV),
0x2b:([(12,34,25,47,'고'),(27,34,40,47,'마'),(42,34,54,47,'우'),(56,34,69,47,'셔'),(71,34,83,47,'라')],17,HV),
0x2c:([(23,33,38,47,'가'),(56,33,72,47,'교')],18,DG),
0x2d:([(24,8,39,23,'승'),(57,8,71,23,'리')],18,DB+VV),
0x2e:([(24,8,39,23,'패'),(57,8,71,23,'배')],18,HV),
0x31:([(24,33,39,47,'완'),(56,33,71,47,'성')],18,HV+VV),
0x4c:([(27,15,53,41,'완')],30,HV),
}
def dopic(i):
    b=rawres(i); A=pic(b); ch,size,dirs=PIC[i]; B=A
    if i==0x4c: B=erase(B,(27,13,54,42),dirs=dirs)
    for n,(x0,y0,x1,y1,c) in enumerate(ch):
        M0=B.copy(); B=erase(B,(x0,y0,x1,y1),dirs=dirs); M=LASTM
        x=np.arange(96)[None,:]
        if i==0x2a and n==1: B[M]=1; B[32,56:73]=1
        if i==0x2d and n==0: B[M]=0
        if i==0x31:
            K=np.zeros_like(M0,bool); K[y0-1:y1+2,x0-1:x1+2]=True
            K&=((x>=33)&(x<=63)); B[K&((M0==3)|(M0==0)|M)&(np.arange(80)[:,None]<46)]=3
        if i==0x29:
            Y=slice(32,49)
            if n==0: B[Y,24:33]=0; B[Y,33]=3; B[Y,34:42]=2
            else: B[Y,57:72]=0; B[Y,72]=3; B[Y,73:75]=2
    E=B.copy()
    for x0,y0,x1,y1,c in ch: draw(B,c,(x0,y0,x1,y1),size)
    return b,A,E,B
for i in PIC:
    b,A,E,B=dopic(i); NEW[i]=(0x81,R[i][4],pack(planar(unpic(B,b))))

def do23():
    b=rawres(0x23); A=pic(b); B=A.copy()
    for x0,y0,x1,y1,side in ((71,2,90,22,0),(4,59,23,79,1)):
        for y in range(y0,y1+1): B[y,x0:x1+1]=B[y,x1+1] if side==0 else B[y,25]
    E=B.copy(); draw(B,'용',(72,4,89,21),20,ink=0,edge=1); draw(B,'비',(5,60,22,77),20,ink=0,edge=1)
    return b,A,E,B
b,A,E,B=do23(); NEW[0x23]=(0x81,R[0x23][4],pack(planar(unpic(B,b))))

# ---------- 정보창 글자: 頑·暗(16x16), 残(16x8), 日 ----------
t=bytearray(rawres(0xc)); base=0x60
def setb(t,codes,A):
    h,w=A.shape
    for y in range(h//8):
        for x in range(w//8): k=codes[y][x]; t[k*16:k*16+16]=a2t(A[y*8:y*8+8,x*8:x*8+8])
def cell(c,w,h,size,**kw):
    A=np.zeros((h,w),int); g=glyph(c,size,**kw); y=(h-g.shape[0]+1)//2; x=(w-g.shape[1]+1)//2; A[y:y+g.shape[0],x:x+g.shape[1]][g]=3; return A
setb(t,[[0,1],[0x10,0x11]],cell('건',16,16,17)); setb(t,[[2,3],[0x12,0x13]],cell('암',16,16,16))
def b8(c): return b''.join(bytes([v,v]) for v in bmp(c))
t[0xa*16:0xb*16]=b8('남'); t[0xb*16:0xc*16]=b8('은'); t[0x1a*16:0x1b*16]=b8('일')
NEW[0xc]=(0x81,R[0xc][4],pack(planar(bytes(t))))
# ---------- 타이틀 ----------
T=bytearray(rawres(0xd)); MP=bytearray(rawres(0xe)); MO=bytes(MP)
def ti(code): return code if code<0x100 else 0
def tset(code,A): T[(code&0xff)*16:(code&0xff)*16+16]=a2t(A)
BG=t2a(T[0xa0*16:0xa0*16+16]); bgc=int(BG[0,0]); assert (BG==bgc).all()
def tch(code,c,ink=3):
    A=BG.copy(); r=bmp(c)
    for y in range(8):
        for x in range(8):
            if r[y]>>(7-x)&1: A[y,x]=ink
    tset(code,A)
for c,k in zip('이어하기인승부',(0xc7,0xc6,0xc8,0xc9,0xcd,0xca,0xcb)): tch(k,c)
full=[list(MO[1440+20*y:1460+20*y]) for y in range(18)]
new=[r[:] for r in full]
new[9][7:11]=[0xc7,0xc6,0xc8,0xc9]
for y in(10,11): new[y][8:14]=[0xcd,0xa0,0xca,0xcb,0xa0,0xa0]
FREE=[0xa6,0xa8,0xaa,0xab,0xad,0xb0,0xb1,0xb6,0xb7,0xb8,0xba,0xbc,0xc1]
line=np.full((8,104),bgc); txt='SD전국전2 천하통일편'
def adv(c): return 4 if c==' ' else 6 if ord(c)<128 else 8
W_=sum(map(adv,txt)); x=(104-W_)//2
for c in txt:
    r=bmp(c) if c!=' ' else bytes(8)
    for y in range(8):
        for k in range(8):
            if r[y]>>(7-k)&1: line[y,x+k]=0
    x+=adv(c)
for k,code in enumerate(FREE): tset(code,line[:,k*8:k*8+8]); assert full[12][3+k]==0xa0; new[12][3+k]=code
# 문 위 로고(ガンダム) 위에 작은 글자
D1=t2a(T[0xd1*16:0xd1*16+16])
for code,c in((0xc2,'건'),(0xc3,'담')):
    A=D1.copy(); r=bmp(c); g=np.array([[bool(r[y]>>(7-x)&1) for x in range(8)] for y in range(8)]); A[dil(g)]=0; A[g]=3; tset(code,A)
for f in range(5):
    for y in range(18):
        for x in range(20):
            o=f*360+y*20+x
            if MO[o]==full[y][x] and full[y][x]!=new[y][x]: MP[o]=new[y][x]
    for y in range(1,18):
        for x in range(19):
            o=f*360+y*20+x
            if MO[o]==0xd3 and MO[o-20]==0xd1: MP[o-20]=0xc2
            if MO[o]==0xd4 and MO[o-20]==0xd1: MP[o-20]=0xc3
NEW[0xd]=(0x81,R[0xd][4],pack(planar(bytes(T)))); NEW[0xe]=(0,R[0xe][4],bytes(MP))
