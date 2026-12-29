import sys
from PIL import Image
o,c,*f=sys.argv[1:]; c=int(c); s=Image.new('RGB',(c*420,-(-len(f)//c)*747))
for i,n in enumerate(f):
    try: s.paste(Image.open(n).convert('RGB').resize((420,747),3),(i%c*420,i//c*747))
    except Exception as e: print(n,e)
s.save(o)
