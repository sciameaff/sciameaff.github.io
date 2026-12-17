# Uso: python3 _pin.py pin.json   (json: {"titolo","sottotitolo","punti":[4 voci brevi],"sez":"cucina|pulizia|casa-smart","out":"pin.png"})
import json, sys, textwrap, os
from PIL import Image, ImageDraw, ImageFont
def font(bold, size):
    for p in (["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","C:/Windows/Fonts/segoeuib.ttf"] if bold else ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","C:/Windows/Fonts/segoeui.ttf"]):
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()
NAVY=(22,58,95); GOLD=(242,177,52); CREAM=(251,250,247)
COL={"cucina":(196,87,47),"pulizia":(47,111,168),"casa-smart":(60,138,90)}
d0=json.load(open(sys.argv[1], encoding="utf-8")); col=COL.get(d0.get("sez"),(196,87,47))
im=Image.new("RGB",(1000,1500),NAVY); d=ImageDraw.Draw(im)
d.rectangle([0,0,1000,22],fill=GOLD)
d.rounded_rectangle([60,90,330,150],radius=30,fill=col); d.text((80,103),"GUIDA",font=font(1,34),fill="white")
size=104 if len(d0["titolo"])<=24 else 84; y=200
for line in textwrap.wrap(d0["titolo"],13 if size==104 else 17): d.text((60,y),line,font=font(1,size),fill="white"); y+=size+16
y+=10
for line in textwrap.wrap(d0.get("sottotitolo",""),30): d.text((60,y),line,font=font(0,50),fill=GOLD); y+=64
pts=d0.get("punti",[])[:4]; y=max(y+50,640)
d.rounded_rectangle([60,y,940,y+90*len(pts)+60],radius=28,fill=CREAM); y+=40
for p in pts:
    d.ellipse([100,y+8,130,y+38],fill=col); d.text((155,y),p[:30],font=font(1,44),fill=NAVY); y+=90
d.polygon([(500,1290),(520,1340),(500,1390),(480,1340)],fill=GOLD)
fb=font(1,46); w=d.textlength("Bussola Acquisti",font=fb); d.text(((1000-w)/2,1405),"Bussola Acquisti",font=fb,fill="white")
im.save(d0.get("out","pin.png")); print("ok", d0.get("out","pin.png"))
