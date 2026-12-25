import sys,re,unicodedata
sys.stdout.reconfigure(encoding='utf8')
d=open('../SD Sengokuden 2 - Tenka Touitsu Hen (Japan).gb','rb').read()
def dec(b):
    t=''.join(bytes([x]).decode('cp932') if 0x20<=x<0x7f or 0xa1<=x<=0xdf else '{%02x}'%x for x in b)
    return unicodedata.normalize('NFC',unicodedata.normalize('NFKC',t).replace('\u3099','\u3099'))
if __name__=='__main__':
    for m in re.finditer(rb'[\x20-\x7e\xa1-\xdf]{4,}',d):
        t=m[0]
        k=sum(0xa6<=x<=0xdf or x==0x20 for x in t)
        if (k>=len(t)*.75 and len(set(t))>3): 
            o=m.start(); print('%05X %X:%04X %3d %s'%(o,o>>14,(o&0x3fff)|(0x4000 if o>>14 else 0),len(t),dec(t)))
