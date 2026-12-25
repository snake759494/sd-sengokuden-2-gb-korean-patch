import sys,re,struct
sys.stdout.reconfigure(encoding='utf8')
from asm import assemble
from ext import d,pb
from res import ent,rle
import ko
rom=bytearray(d)
EB,GB=0x0e,0x0f
def fo(b,a): return a if a<0x4000 else b*0x4000+(a&0x3fff)
def put(o,bs,old=None):
    if old is not None: assert d[o:o+len(old)]==old,(hex(o),d[o:o+len(old)].hex())
    rom[o:o+len(bs)]=bs
# ---------- 글자 ----------
bdf={};rows=None
for l in open('font/Galmuri7.bdf',encoding='utf8'):
    w=l.split()
    if not w: continue
    if w[0]=='ENCODING': enco=int(w[1])
    elif w[0]=='BBX': bb=list(map(int,w[1:5])); rows=None
    elif w[0]=='BITMAP': rows=[]
    elif w[0]=='ENDCHAR': bdf[enco]=(bb,rows); rows=None
    elif rows is not None: rows.append(int(w[0],16)<<(16-4*len(w[0])))
def bmp(c):
    r=[0]*8
    pass
    (w,h,x,y),rw=bdf[ord(c)]; top=8-(y+h)
    for k,v in enumerate(rw):
        yy=top+k
        if 0<=yy<8: r[yy]|=(v>>8>>x)&255
        elif v: print('잘림',c)
    return bytes(r)
glist=['\0']
RAWT={' ':0x90,'!':0xac,'.':0xab,'-':0xee,':':0xbf,'?':0xad,'「':0xba,'」':0xaf}
for i in range(10): RAWT[str(i)]=0xb0+i
for i in range(26): RAWT[chr(65+i)]=0x91+i
def gw(c):
    if c in RAWT: return 0x4000|RAWT[c]
    if c not in glist: glist.append(c)
    return glist.index(c)
strs=[None]
def tok(t):
    b=[gw(c) for c in t]; b[-1]|=0x8000; b=struct.pack('<%dH'%len(b),*b)
    if b not in strs: strs.append(b)
    i=strs.index(b); assert i<0xff; return bytes([0xf0,i])
def enc(t):
    o=b''
    for m in re.finditer(r'\{(\d)\}|([^{]+)',t):
        if m[1]: o+=bytes([0xf0+int(m[1])])
        elif re.search('[가-힣「」]',m[2]): o+=tok(m[2])
        else: o+=m[2].encode('ascii')
    return o
DISP=[]   # (주소,[(x,y,표시문장)])
def block(a,ls,cmd):
    old,e=pb(a,cmd)
    assert len(old)==len(ls),(hex(a),len(old),len(ls)); out=b''
    for n,((x,y,s),k) in enumerate(zip(old,ls)):
        if k: x,y,t=k; s=enc(t); assert x>=0xe0 or x+len(re.sub(r'\{.\}','0',t))<=20,(hex(a),t)
        if out: out+=b'\0'
        out+=(b'\1' if cmd else b'')+bytes([x,y])+s
    # 원본이 00 FF로 끝나는 경우도 FF만으로 같게 동작
    out+=b'\xff'; assert len(out)<=e-a,(hex(a),len(out),e-a); put(a,out)
for a,l in ko.C.items(): 
    if a!=0x6a5a: block(a,l,1)
for a,l in ko.W.items(): block(a,l,0)
w=lambda a:d[a]|d[a+1]<<8
for i,n in enumerate(ko.CAST):
    p=(11-len(n))//2; block(w(0x24e3+2*i),[(0xe0,0xe1,' '*p+n)],1)
o=0x684e; end=0x6a28
for no,t in ko.CHAP:
    h='제%s화'%no; b=b''.join([b'\1',bytes([(20-len(h))//2,14]),enc(h),b'\0\1',bytes([(20-len(t))//2,16]),enc(t),b'\xff'])
    put(o,b); o+=len(b)
assert o<=end; tail=d[0x6a28:0x6a41]; put(o,tail+b'\xff'*(0x6a41-o-len(tail)))
nb=b''.join((enc(n) if n else b'')+b'\xff' for n in ko.NAMES); assert len(nb)<=0x622e-0x6109; put(0x6109,nb+b'\xff'*(0x622e-0x6109-len(nb)))
put(0x0a8e,b'\xba\xaf',old=b'\x90\x90')   # 「」: 원본 글꼴에 있으나 표에서 빠진 것
# ---------- 자원 압축 ----------
def pack(raw):
    out=bytearray();i=0;lit=bytearray()
    def fl():
        nonlocal lit
        while lit: out.append(0xc0+min(len(lit),63)); out.extend(lit[:63]); lit=lit[63:]
    while i<len(raw):
        best=(0,None)
        for u,base in((1,0),(2,0x60),(4,0x80),(8,0xa0)):
            p=raw[i:i+u]; n=1
            if len(p)<u: continue
            while n<32 and raw[i+n*u:i+n*u+u]==p: n+=1
            if u==1:
                cost=1 if p[0] in(0,255) else 2; code=bytes([n]) if p[0]==0 else bytes([0x20+n]) if p[0]==255 else bytes([0x40+n,p[0]])
            else: cost=1+u; code=bytes([base+n])+p
            g=n*u-cost
            if g>best[0]: best=(g,(n*u,code))
        if best[0]>=(2 if lit else 1): fl(); out+=best[1][1]; i+=best[1][0]
        else: lit.append(raw[i]); i+=1
    fl(); out.append(0); return bytes(out)
def planar(t): return b''.join(t[k:k+16:2]+t[k+1:k+16:2] for k in range(0,len(t),16))
R={e[0]:e for e in ent()}
def rawres(i):
    _,b,t,s,dst,n,q=R[i]; o=b*0x4000+s-0x4000
    if t==0x81:
        r=rle(o)[0]; m=len(r)//16*16; return b''.join(bytes(r[k+j//2+8*(j&1)] for j in range(16)) for k in range(0,m,16))
    if t&0x80: return rle(o)[0]
    return d[o:o+n]
NEW={}   # id -> (type,dst,data)
def newtiles(i,t): NEW[i]=(0x81,R[i][4],pack(planar(t)))
font=bytearray(rawres(3)); assert len(font)==0x700
def ft(code,b): 
    for y in range(8): font[(code-0x90)*16+2*y]=font[(code-0x90)*16+2*y+1]=b[y]
SLOTS=list(range(0xc0,0xee))+list(range(0xf0,0xf9))+[0xfb,0xfc,0xae,0xef,0xbb,0xbc]
NS=len(SLOTS); assert NS==61
for c in SLOTS: ft(c,bytes(8))
ft(0xbd,bmp('화')); ft(0xbe,bmp('일')); NEW[3]=(0x81,0x8900,pack(planar(bytes(font))))
exec(open('gfx.py',encoding='utf8').read())
# ---------- 편지 화면 ----------
LG=['\0'];LM=bytearray(360)
for x,y,t in ko.C[0x6a5a]:
    for k,c in enumerate(t):
        if c in ' ': continue
        if c not in LG: LG.append(c)
        LM[y*20+x+k]=LG.index(c)
assert len(LG)<=128; print('편지 글자',len(LG))
def anyb(c): return bmp(c) if c!='\0' else bytes(8)
LGB=b''.join(anyb(c) for c in LG)
# ---------- 엔진 ----------
LO,HI,US,NW=0xce00,0xce40,0xce80,0xcec0
RING,NOR,BAS=0xcf00,0xcf01,0xcf02
SPS,RES,STK=0xcf04,0xcf06,0xcff0   # HRAM 스택이 작아 엔진은 따로 둔 스택을 씀
ENG=r'''
 jp ESTR
 jp REST
 jp NEND
 jp LETT
ESTR: ld l,a
 ld h,$00
 add hl,hl
 ld bc,STB
 add hl,bc
 ld a,(hl+)
 ld h,(hl)
 ld l,a
E1: ld a,(hl+)
 ld c,a
 ld a,(hl+)
 ld b,a
 push hl
 bit 6,b
 jr nz,E2
 push de
 push bc
 res 7,b
 call SLOT
 ld a,c
 pop bc
 pop de
 ld c,a
E2: pop hl
 bit 7,b
 ret nz
 ld a,d
 sub $80
 cp $20
 jr nc,E3
 call $04BB
E3: ld a,c
 ld (de),a
 inc de
 jr E1
; bc=글자 번호 -> c=타일
SLOT: ld hl,LO
 ld e,NS
S1: ld a,(hl)
 cp c
 jr nz,S2
 set 6,l
 ld a,(hl)
 res 6,l
 cp b
 jr z,HIT
S2: inc l
 dec e
 jr nz,S1
 call ALLOC
 ld h,hi(LO)
 ld l,e
 ld (hl),c
 set 6,l
 ld (hl),b
 set 7,l
 ld a,(NOR)
 ld (hl),a
 res 6,l
 ld (hl),$01
 or a
 jr nz,S3
 push de
 call REND
 pop de
S3: ld l,e
HIT: ld a,l
 or $80
 ld l,a
 ld (hl),$01
 and $3F
 ld e,a
TILE: ld d,$00
 ld hl,SLT
 add hl,de
 ld c,(hl)
 ret
; e=빈 자리
ALLOC: call TRY
 ret z
 call MARK
 xor a
 ld (RING),a
 call TRY
 ret z
 ld a,(RING)
 cp NS
 jr c,A1
 xor a
A1: ld e,a
 inc a
 ld (RING),a
 ret
TRY: ld a,(RING)
T1: cp NS
 jr nc,T9
 ld e,a
 inc a
 ld (RING),a
 ld h,hi(US)
 ld l,e
 set 7,l
 ld a,(hl)
 or a
 ret z
 ld a,(RING)
 jr T1
T9: or a
 ret
MARK: push bc
 push de
 ld hl,US
 ld b,NS
 xor a
M1: ld (hl+),a
 dec b
 jr nz,M1
 ld hl,$9800
 ld bc,$0800
 call MK
 ld hl,$DC00
 ld bc,$0078
 call MK
 ld hl,$DE15
 ld bc,$0078
 call MK
 ld hl,$C5A1
 ld bc,$0007
 call MK
 pop de
 pop bc
 ret
MK: bit 7,h
 jr z,K1
 ld a,h
 cp $A0
 jr nc,K1
 ldh a,($FF40)
 bit 7,a
 jr z,K1
K0: di
K4: ldh a,($FF41)
 and $02
 jr nz,K4
 ld a,(hl+)
 ei
 jr K5
K1: ld a,(hl+)
K5: sub $AE
 jr c,K2
 push hl
 ld e,a
 ld d,$00
 ld hl,INV
 add hl,de
 ld a,(hl)
 cp $FF
 jr z,K3
 or $80
 ld l,a
 ld h,hi(US)
 ld (hl),$01
K3: pop hl
K2: dec bc
 ld a,b
 or c
 jr nz,MK
 ret
; e=자리, bc=글자
REND: push bc
 ld a,(BAS)
 or a
 jr nz,R0
 ld a,$89
R0: ld b,a
 push bc
 call TILE
 ld a,c
 sub $90
 pop bc
 ld l,a
 ld h,$00
 add hl,hl
 add hl,hl
 add hl,hl
 add hl,hl
 ld c,$00
 add hl,bc
 ld e,l
 ld d,h
 pop bc
 ld l,c
 ld h,b
 add hl,hl
 add hl,hl
 add hl,hl
 ld bc,GLY
 add hl,bc
 ld c,$08
R1: ld a,(hl+)
 ld b,a
 ldh a,($FF40)
 bit 7,a
 jr z,R3
 di
R2: ldh a,($FF41)
 and $02
 jr nz,R2
 ld a,b
 ld (de),a
 inc de
 ld (de),a
 inc de
 ei
 jr R4
R3: ld a,b
 ld (de),a
 inc de
 ld (de),a
 inc de
R4: dec c
 jr nz,R1
 ret
REST: ld a,($C433)
 ld (BAS),a
 ld e,$00
G1: ld h,hi(LO)
 ld l,e
 ld c,(hl)
 set 6,l
 ld b,(hl)
 ld a,b
 or c
 jr z,G2
 push de
 call REND
 pop de
G2: inc e
 ld a,e
 cp NS
 jr nz,G1
 xor a
 ld (BAS),a
 ret
NEND: ld hl,NW
 ld b,NS
N1: ld a,(hl)
 or a
 jr z,N2
 xor a
 ld (hl),a
 res 7,l
 ld (hl),a
 res 6,l
 ld (hl),a
 set 6,l
 set 7,l
N2: inc l
 dec b
 jr nz,N1
 xor a
 ld (NOR),a
 ret
LETT: ld hl,LGL
 ld de,$9000
 ld bc,LGN
L1: ld a,(hl+)
 ld (de),a
 inc de
 ld (de),a
 inc de
 dec bc
 ld a,b
 or c
 jr nz,L1
 ld hl,LMP
 ld de,$9800
 ld b,18
L2: ld c,20
L3: ld a,(hl+)
 ld (de),a
 inc de
 dec c
 jr nz,L3
 ld a,e
 add a,$0C
 ld e,a
 jr nc,L4
 inc d
L4: dec b
 jr nz,L2
 ret
'''
S0=dict(LO=LO,HI=HI,US=US,NW=NW,RING=RING,NOR=NOR,BAS=BAS,NS=NS,LGN=len(LGB))
for k in('STB','SLT','INV','GLY','LGL','LMP'): S0[k]=0x5000
eng,_=assemble(ENG,0x4000,S0)
p=0x4000+len(eng); data=bytearray()
def add(k,b):
    global p
    S0[k]=p; data.extend(b); p+=len(b)
add('SLT',bytes(SLOTS)); inv=bytearray(b'\xff'*(0x100-0xae))
for i,c in enumerate(SLOTS): inv[c-0xae]=i
add('INV',inv); add('GLY',b''.join(anyb(c) for c in glist)); add('LGL',LGB); add('LMP',bytes(LM))
q=p+2*len(strs); tb=b'\0\0'; sb=b''
for b in strs[1:]: tb+=struct.pack('<H',q+len(sb)); sb+=b
add('STB',tb+sb)
eng,SY=assemble(ENG,0x4000,S0); blob=eng+bytes(data); put(EB*0x4000,blob)
print('엔진',hex(len(eng)),'뱅크0E 끝',hex(p),'글자',len(glist)-1,'문장',len(strs)-1)
# ---------- 뱅크 0 ----------
B0=r'''
H37: cp $F0
 jr z,TOK
 push hl
 cp $A0
 jp $0A3A
TOK: ld a,(hl+)
 push hl
 ld (SPS),sp
 ld sp,STK
 push bc
 ld b,a
 ld a,($7FFF)
 push af
 ld a,EB
 ld ($2180),a
 ld a,b
 call $4000
 pop af
 ld ($2180),a
 ld a,c
 pop bc
 ld (RES),a
 ld hl,SPS
 ld a,(hl+)
 ld h,(hl)
 ld l,a
 ld sp,hl
 ld a,(RES)
 pop hl
 ret
FH: call $07FC
 ld a,($C22C)
 cp $03
 ret nz
 push hl
 ld hl,$4003
FAR: ld (SPS),sp
 ld sp,STK
 push bc
 push de
 ld a,($7FFF)
 push af
 ld a,EB
 ld ($2180),a
 call CHL
 pop af
 ld ($2180),a
 pop de
 pop bc
 ld hl,SPS
 ld a,(hl+)
 ld h,(hl)
 ld l,a
 ld sp,hl
 pop hl
 ret
CHL: jp hl
NM1: push af
 ld a,$01
 ld (NOR),a
 pop af
 jp $5652
NM2: push hl
 ld a,$03
 ld de,$8100
 call $0B73
 pop hl
 ld de,$9370
 ld c,$07
 call $2F47
 push hl
 ld hl,$4006
 jr FAR
LET: push hl
 ld hl,$4009
 jr FAR
'''
b0,S=assemble(B0,0x3b10,dict(S0,EB=EB,SPS=SPS,RES=RES,STK=STK)); assert d[0x3b0c:0x4000]==b'\xff'*(0x4000-0x3b0c); put(0x3b10,b0)
def P(a,src,old):
    b,_=assemble(src,a,S); put(a,b,bytes.fromhex(old)); assert len(b)==len(old)//2
P(0x0a37,'jp H37','e5fea0'); P(0x0bbc,'call FH','cdfc07')
P(0x2f1a,'call NM1','cd5256'); P(0x2f2c,'jp NM2','c3422f')
P(0x0178,'call LET;;nop;;nop;;nop','215a6acdc505')
P(0x01b8,'ld a,GB' if 0 else 'ld a,$0F','3e0d')
# ---------- 새 자원 ----------
free={EB:p,GB:0x4000}; dirs={EB:[],GB:[]}
for i,(t,dst,b) in sorted(NEW.items(),key=lambda x:-len(x[1][2])):
    for k in(GB,EB):
        if free[k]+len(b)+8*len(NEW)+9<=0x7ffd:
            put(fo(k,free[k]),b); dirs[k].append(struct.pack('<BBHHH',i,t,free[k],dst,0 if t else len(b))); free[k]+=len(b); break
    else: raise Exception('공간 부족')
for k in(EB,GB):
    b=b''.join(dirs[k])+b'\xff'; put(fo(k,free[k]),b); put(k*0x4000+0x3ffd,struct.pack('<HB',free[k],k))
    print('뱅크%X'%k,hex(free[k]+len(b)),len(dirs[k]))
x=0
for v in rom[0x134:0x14d]: x=(x-v-1)&255
rom[0x14d]=x; rom[0x14e]=rom[0x14f]=0; s=sum(rom)&0xffff; rom[0x14e]=s>>8; rom[0x14f]=s&255
OUT='../SD Sengokuden 2 - Tenka Touitsu Hen (Korean).gb'
if __name__=='__main__': open(OUT,'wb').write(rom)
