from gbdis import dis
d=open('../SD Sengokuden 2 - Tenka Touitsu Hen (Japan).gb','rb').read()
for bk in range(14):
    o=bk*0x4000; e=o+0x4000; f=open('b%d.lst'%bk,'w')
    while o<e:
        ad=o if bk==0 else 0x4000+(o&0x3fff)
        s,l=dis(d[:e]+b'\0\0',o,ad); f.write('%X:%04X %-7s %s\n'%(bk,ad,d[o:o+l].hex(),s)); o+=l
