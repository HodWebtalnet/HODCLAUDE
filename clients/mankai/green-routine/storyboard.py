# One-page storyboard for client approval. Usage: FD=<fonts dir> python3 -I storyboard.py
import os
from PIL import Image, ImageDraw, ImageFont
FD=os.environ["FD"]; H_=lambda s: ImageFont.truetype(f"{FD}/Manhattan-650.ttf", s); B=lambda s: ImageFont.truetype(f"{FD}/SimonaPro-Medium.ttf", s)
GREEN=(0,67,18); LIME=(192,249,110); INK=(40,40,36); GREY=(110,110,100); BG=(250,248,243)
LTR=lambda s: "⁦" + s + "⁩"                                  # keep number ranges left-to-right inside RTL text
W,H=1920,1400; im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
def rt(x,y,t,f,fill): d.text((x,y),t,font=f,fill=fill,direction="rtl",language="he",anchor="ra")
d.rectangle([0,0,W,120],fill=GREEN)
rt(W-60,30,"מנקאי | שיגרה ירוקה | סטוריבורד לאישור",H_(52),LIME)
d.text((60,44),"Reference sketch v1 · 9:16 · ~22s",font=B(26),fill=(220,235,220))
scenes=[("frames/f1.png","1","0–5","מטבח, אור בוקר","כפית אבקה בכוס מים, ערבוב,\nוהמים מוריקים. קומקום מהביל ברקע.","כפית כשמתחשק לערבב."),
        ("frames/f2.png","2","5–10","ליד דלת היציאה","כמוסות מכיס המעיל, מפתחות על הוו,\nהדלת נפתחת אל האור.","כמוסות כשנוח לקחת."),
        ("frames/f3.png","3","10–15","מחבת על הגז","כפית אבקה נכנסת לביצים טרופות,\nמרית מקפלת חביתה עם נקודות ירוקות.","או בחביתה של הבוקר."),
        ("frames/f4.png","4","15–19","משטח בהיר","אבקה וכמוסות יחד באור רך.\n(בהפקה: צילום מוצר אמיתי)","שיגרה ירוקה. איך שנוח לכם.")]
fw,fh=400,711; gap=(W-4*fw)//5
for k,(p,n,tm,title,desc,txt) in enumerate(scenes):
    x=W-gap-(k+1)*fw-k*gap; y=170
    src=Image.open(p).convert("RGB")
    if src.width/src.height>0.6:
        card=Image.new("RGB",(fw,fh),(236,232,224)); card.paste(src.resize((fw,fw)),(0,(fh-fw)//2)); src=card
    else: src=src.resize((fw,fh))
    im.paste(src,(x,y)); d.rectangle([x,y,x+fw,y+fh],outline=(210,205,195),width=2)
    d.ellipse([x+fw-64,y+14,x+fw-14,y+64],fill=GREEN); d.text((x+fw-39,y+39),n,font=H_(30),fill=LIME,anchor="mm")
    ty=y+fh+22; rt(x+fw,ty,f"{title} · {LTR(tm)} שנ׳",H_(30),GREEN); ty+=48
    for ln in desc.split("\n"): rt(x+fw,ty,ln,B(22),INK); ty+=32
    ty+=10; bb=d.textbbox((0,0),txt,font=H_(26),direction="rtl",language="he"); tw=bb[2]-bb[0]
    d.rounded_rectangle([x+fw-tw-36,ty,x+fw,ty+50],radius=25,fill=(255,255,255),outline=(220,215,205)); rt(x+fw-18,ty+11,txt,H_(26),GREEN)
y=H-150; d.line([60,y,W-60,y],fill=(220,215,205),width=2)
rt(W-60,y+22,f"סיום ({LTR('19–22')} שנ׳): כרטיס שקט – לוגו + \"ירק מים טבעי. גדל בקיבוץ בארי.\"",B(24),INK)
rt(W-60,y+62,"שפה: דוקומנטרי ביתי, מצלמה ביד, אור בוקר טבעי, רק ידיים, בלי מספרים ובלי גרפיקה. סאונד: פולי טבעי + מוזיקה רכה.",B(24),GREY)
im.save("storyboard-v1.png"); im.save("storyboard-v1.pdf",resolution=150)
