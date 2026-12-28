import sys
from PIL import Image
n=sys.argv[2:]; o=Image.new('RGB',(500*len(n),889))
for i,k in enumerate(n): o.paste(Image.open(f'v3/stills/{k}.png').convert('RGB').resize((500,889),3),(500*i,0))
o.save(sys.argv[1])
