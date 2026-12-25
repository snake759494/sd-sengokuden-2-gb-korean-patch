import sys
d=open('../SD Sengokuden 2 - Tenka Touitsu Hen (Japan).gb','rb').read()
def rle(o,xor=False):
    """returns (raw bytes stream, end)"""
    out=bytearray()
    while True:
        c=d[o];o+=1
        if c==0: return bytes(out),o
        if c<0x21: out+=b'\0'*c
        elif c<0x41: out+=b'\xff'*(c-0x20)
        elif c<0x61: out+=bytes([d[o]])*(c-0x40);o+=1
        elif c<0x81: out+=d[o:o+2]*(c-0x60);o+=2
        elif c<0xa1: out+=d[o:o+4]*(c-0x80);o+=4
        elif c<0xc1: out+=d[o:o+8]*(c-0xa0);o+=8
        else: out+=d[o:o+c-0xc0];o+=c-0xc0
def ent():
    r=[]
    for b in range(1,16):
        o=b*0x4000; p=d[o+0x3ffd]|d[o+0x3ffe]<<8
        if p in(0,0xffff) or not 0x4000<=p<0x8000: print('b',b,hex(p)) if __name__=='__main__' else 0; continue
        q=o+p-0x4000
        while d[q]!=0xff:
            e=d[q:q+8]; r.append((e[0],b,e[1],e[2]|e[3]<<8,e[4]|e[5]<<8,e[6]|e[7]<<8,q)); q+=8
    return r
if __name__=='__main__':
    for i,b,t,s,dst,n,q in ent():
        x=''
        so=b*0x4000+s-0x4000
        if t&0x80:
            k=so+(4 if (t&0x7f)>=2 else 0)
            try: raw,e=rle(k); x='raw %x end %x:%04x'%(len(raw),b,e-b*0x4000+0x4000)
            except Exception as E: x='ERR'
            m=len(raw)
        else: m=n
        if t&0x7f==2: x+=' map@%02x%02x %dx%d'%(d[so+1],d[so],d[so+2],d[so+3])
        print('%02x b%x t%02x src %04x dst %04x n %04x %s %s'%(i,b,t,s,dst,n,x,'*' if dst<0x9000 and dst+m>0x8900 and dst>=0x8000 else ''))
