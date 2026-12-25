import sys
sys.stdout.reconfigure(encoding='utf8')
S=" ABCDEFGHIJKLMNOPQRSTUVWXYZ・!?”」0123456789「‥。話日:あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん-=ぁぃぅぇぉゃゅょっ♥©゛゜_ →"
T={0x90+i:c for i,c in enumerate(S)}
def s(b): return ''.join(T.get(x,'{%02x}'%x) for x in b)
