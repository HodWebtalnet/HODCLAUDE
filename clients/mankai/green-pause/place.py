# puts the glass of every still on one spot: (name, file, box l,t,r,b in 420x747 units) -> stills/<name>.png 1080x1920
from PIL import Image,ImageDraw
import sys
S=[('n1','v3A_c',176,337,244,433),('n2','v3D2_b',579-420+0,405,667-420+0,524),('n3','v3B_a',192,325,254,427),('n4','v3E_a',193,440,268,545),('n5','v3C_a',171,312,250,425),('n6','v3F2_a',157,390,255,543),('n7','v3G_a',157,390,255,543)]
sh=Image.new('RGB',(7*360,640))
for i,(n,f,l,t,r,b) in enumerate(S):
    a=Image.open(f'stills/{f}.png').convert('RGB'); w,h=a.size; u=w/420; cx,cy=(l+r)/2/420,b/(h/u)
    tw=.243 if n in('n6','n7') else .241 if n=='n5' else .232; s=tw/((r-l)/420); TX,TB=.4905,.727
    vw=1/s; x0=min(max(cx-TX*vw,0),1-vw); y0=min(max(cy-TB*vw,0),1-vw); print(n,'scale %.2f'%s,'glass at x %.3f foot %.3f'%((cx-x0)*s,(cy-y0)*s))
    o=a.resize((1080,1920),Image.LANCZOS,box=(x0*w,y0*h,(x0+vw)*w,(y0+vw)*h)); o.save(f'stills/{n}.png'); q=o.resize((360,640)); d=ImageDraw.Draw(q)
    for X in (TX-.116,TX+.116): d.line([(X*360,330),(X*360,480)],fill=(255,0,0))
    d.line([(100,TB*640),(260,TB*640)],fill=(255,0,0)); sh.paste(q,(i*360,0))
sh.save(sys.argv[1])
