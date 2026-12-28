import sys
from PIL import Image
n=sys.argv[2:]; o=Image.new('RGB',(432*len(n),768))
for i,x in enumerate(n): o.paste(Image.open(x if '/' in x else f'stills/{x}.png').convert('RGB').resize((432,768)),(i*432,0))
o.save(sys.argv[1])
