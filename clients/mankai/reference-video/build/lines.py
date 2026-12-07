import sys
from PIL import Image, ImageDraw
W,H=496,864
pts={"walnut":(138,205),"tea":(352,195),"glass":(98,358),"plate":(298,425),"salad":(140,625),"shoes":(350,700)}
edges=[("walnut","tea"),("walnut","glass"),("tea","plate"),("glass","plate"),("glass","salad"),("plate","salad"),("plate","shoes"),("salad","shoes")]
for n in range(1,len(edges)+1):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for a,b in edges[:n]: d.line([pts[a],pts[b]],fill=(0,67,18,230),width=3)
    for k,(x,y) in pts.items(): d.ellipse([x-7,y-7,x+7,y+7],fill=(192,249,110,255),outline=(0,67,18,255),width=2)
    im.save(f"{sys.argv[1]}/lines_{n:02d}.png")
