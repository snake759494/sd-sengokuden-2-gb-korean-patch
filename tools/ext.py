from jis import d,dec
def pb(a,cmd):
    """블록 파싱: [(x,y,raw)], end"""
    r=[];o=a
    while True:
        if d[o]==0xff: return r,o+1
        if cmd:
            assert d[o]==1,(hex(a),hex(o),d[o]); o+=1
        x,y=d[o],d[o+1];o+=2;s=o
        while d[o] not in(0,0xff): o+=1
        r.append((x,y,d[s:o]))
        if d[o]==0xff: return r,o+1
        o+=1
w=lambda a:d[a]|d[a+1]<<8
C=[0x2250,0x2fa9,0x2fdc,0x3071,0x323a,0x33f7,0x34c3,0x43e8,0x4402,0x480e,0x48e2,0x48fd,0x4971,0x498f,0x49d6,0x4a4a,0x4a72,0x59e1,0x5a23,0x6587,0x656f,0x65ab,0x65ea,0x6a5a]
C+=[w(0x24e3+2*i) for i in range(18)]
C+=[w(0x674d+2*i) for i in range(5)]
W=[0x5339,0x533f,0x5344,0x543d,0x544d,0x5453,0x54ee,0x551e,0x554e,0x557e,0x55ae,0x55de]
W+=[w(0x547d+2*i) for i in range(4)]+[w(0x54bb+2*i) for i in range(7)]
if __name__=='__main__':
    print(d[0x34a8:0x34c5].hex(' '),'|',d[0x4984:0x4994].hex(' '), d[0x5475:0x5490].hex(' '))
    for a in C:
        for t in(0,):
            try: r,e=pb(a,1)
            except AssertionError as E: print('??',E); continue
            print('C%04x-%04x'%(a,e)); [print('   ',x,y,len(s),repr(dec(s))) for x,y,s in r]
    for a in W:
        r,e=pb(a,0); print('W%04x-%04x'%(a,e)); [print('   ',x,y,len(s),repr(dec(s))) for x,y,s in r]
    o=0x684e
    while o<0x6a41:
        r,e=pb(o,1); print('C%04x-%04x'%(o,e),[(x,y,len(s),dec(s)) for x,y,s in r]); o=e
    o=0x6109;i=0
    while o<0x622e:
        e=d.index(0xff,o); print(i,'N%04x'%o,e-o,dec(d[o:e])); o=e+1;i+=1
