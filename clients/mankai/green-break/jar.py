# jar.py in.png out.png : composites the client's real jar (ref/powder1.png) on the desk, back left, slightly out of focus
import sys,numpy as np
from PIL import Image,ImageFilter,ImageDraw
im=Image.open(sys.argv[1]).convert('RGB'); X,BASE,WD,BL=195,1185,350,0.9     # centre-left x, base y, width, blur (2k canvas 1536x2752)
k=1500/1040; p=Image.open('ref/powder1.png').convert('RGB')
x0,x1,y0,y1=[int(v*k) for v in(1068-880,1514-880,404,786)]
j=np.asarray(p.crop((x0,y0,x1,y1))).astype(float); h,w=j.shape[:2]
# the powder bowl hides the lower-right corner: rebuild it from the mirrored left base / plain label green
bx=int((1450-1068)*k); by=int((655-404)*k); lab=int((722-404)*k)
g=j[int((700-404)*k),int((1400-1068)*k)]
ref=j.copy(); cx=220*k; R=216*k
edge=lambda x:(330-24*(1-np.sqrt(max(0,1-((x-cx)/R)**2)))*1.0)*k       # label's lower edge (symmetric ellipse arc)
cb=int(cx); lime=np.median(ref[by-60:by-6,bx+4:bx+16].reshape(-1,3),0)
for x in range(w):
    e=edge(x); f=1-0.45*(abs(x-cx)/R)**4
    for y in range(int(300*k),h):                      # amber foot: smooth, from the centre column
        if y>=e: j[y,x]=ref[min(h-1,int(y-e+edge(cb)+3)),cb-60:cb+60].mean(0)*f
    if x>=bx:
        for y in range(by,int(e)):                     # right part of the label, hidden by the bowl in the photo
            j[y,x]=lime*(1-0.12*((x-bx)/(w-bx))**2)
# matte: rounded jar silhouette
m=Image.new('L',(w*4,h*4),0); d=ImageDraw.Draw(m); S=lambda v:[int(a*k*4) for a in v]
d.rounded_rectangle(S((9,8,439,122)),radius=int(18*k*4),fill=255); d.ellipse(S((9,6,439,44)),fill=255)
d.rectangle(S((17,110,431,150)),fill=255); d.rounded_rectangle(S((8,118,440,374)),radius=int(34*k*4),fill=255); d.ellipse(S((22,340,426,376)),fill=255)
m=np.asarray(m.resize((w,h),Image.LANCZOS)).astype(float)
src=np.asarray(p.crop((x0,y0,x1,y1))).astype(float); bg=(src[...,0]>205)&(src[...,1]>205)&(src[...,2]<175)
yy,xx=np.mgrid[:h,:w]; bg&=~((yy>int((560-404)*k))&(yy<int((722-404)*k))&(xx>int(14*k))&(xx<int(436*k)))   # keep the lime label itself
bg&=~((xx>=bx)&(yy>=by))
for y in range(int((728-404)*k),h):                       # smooth rounded foot, symmetric
    u=(y/k-(728-404))/(777-728); u=min(max(u,0),1); half=(431-9)/2*k*(1-0.115*(1-np.sqrt(max(0,1-u**2.6)))); cx=220*k
    ins=np.clip(half-abs(xx[y]-cx)+.5,0,1); sag=(372-9*(((xx[y]-cx)/(200*k))**2))*k; m[y]=255*ins*np.clip(sag-y+.5,0,1)
    dark=j[y].copy(); lum=src[y].mean(1); bad=(src[y][:,0]>85)&(src[y][:,1]>75)&(src[y][:,2]<0.75*src[y][:,1])&(y>int((735-404)*k))
bg&=yy<int((728-404)*k)
m[bg]=0; m=Image.fromarray(m.astype('uint8')).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(1))
sh=np.linspace(0.80,1.0,w)[None,:,None]; j=np.clip(j*sh*np.array([.93,.93,.97])+4,0,255)   # light from back right, cooler
J=Image.fromarray(j.astype('uint8')); s=WD/w; sz=(WD,int(h*s)); J=J.resize(sz,3); m=m.resize(sz,3)
pad=30; A=Image.new('RGB',(sz[0]+2*pad,sz[1]+2*pad)); A.paste((40,30,26),(0,0)+A.size); A.paste(J,(pad,pad),m); M=Image.new('L',A.size,0); M.paste(m,(pad,pad))
A=A.filter(ImageFilter.GaussianBlur(BL)); M=M.filter(ImageFilter.GaussianBlur(BL))
s1=Image.new('L',im.size,0); d=ImageDraw.Draw(s1); d.ellipse((X-150,BASE-46,X+WD-20,BASE+16),fill=95); s1=s1.filter(ImageFilter.GaussianBlur(22))
s2=Image.new('L',im.size,0); d=ImageDraw.Draw(s2); d.ellipse((X+6,BASE-34,X+WD-6,BASE+9),fill=190); s2=s2.filter(ImageFilter.GaussianBlur(8))
for q in(s1,s2): im=Image.composite(Image.new('RGB',im.size,(38,28,22)),im,q)
im.paste(A,(X-pad,BASE-sz[1]-pad),M); im.save(sys.argv[2])
