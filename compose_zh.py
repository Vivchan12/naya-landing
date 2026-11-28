from PIL import Image, ImageDraw, ImageFont
import glob
A='ref/assets/'
F=lambda n,s: ImageFont.truetype(glob.glob(A+n+'*')[0],s)
CJK=lambda s: ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',s,index=4)
INK=(30,58,58); BG=(244,236,218); MUT=(75,91,82); LINE=(200,190,165)
CW=375; G=34; M=60; ncol=3
langs=[('zh-Hant-HK','繁體中文（香港）'),('zh-Hans','简体中文（新加坡、内地）')]
fulls={}
for L,_ in langs:
    im=Image.open(f'qa/z_{L}_m_full.png'); im=im.resize((CW,int(im.height*CW/im.width)),Image.LANCZOS); fulls[L]=im
colh=max(-(-im.height//ncol) for im in fulls.values())
groupw=ncol*CW+(ncol-1)*G; W=M*2+2*groupw+90
dfirst={L:Image.open(f'qa/z_{L}_d_first.png') for L,_ in langs}
dw=(W-2*M-90)//2-0; 
for L in dfirst: d=dfirst[L]; dfirst[L]=d.resize((int(d.width*0.62),int(d.height*0.62)),Image.LANCZOS)
mfirst={L:Image.open(f'qa/z_{L}_m_first.png') for L,_ in langs}
for L in mfirst: m=mfirst[L]; mfirst[L]=m.resize((int(m.width*dfirst[L].height/m.height),dfirst[L].height),Image.LANCZOS)
top=190; row1=dfirst['zh-Hans'].height
H=top+50+row1+150+colh+M
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
d.text((M,48),'NAYA beta page · 繁體 and 简体',font=CJK(54),fill=INK)
d.text((M,120),'Review draft for Viv · 15 Nov 2026 · not published · one file with an EN / 繁 / 简 switch · pink dashed tags mark placeholders and items to confirm',font=F('Mulish_500Medium',22),fill=MUT)
def card(x,y,img,label):
    d.rounded_rectangle((x-2,y-2,x+img.width+2,y+img.height+2),10,outline=LINE,width=2); im.paste(img,(x,y)); d.text((x,y-38),label,font=CJK(22),fill=INK)
x=M; y=top+40
for L,name in langs:
    card(x,y,dfirst[L],f'{name} · desktop 1400 × 900 first screen'); x+=dfirst[L].width+30
    card(x,y,mfirst[L],'mobile'); x+=mfirst[L].width+60
y2=y+row1+110
for gi,(L,name) in enumerate(langs):
    gx=M+gi*(groupw+90)
    d.text((gx,y2-56),f'{name} · mobile 375 wide, full length, reading left to right',font=CJK(24),fill=INK)
    f=fulls[L]
    for i in range(ncol):
        part=f.crop((0,i*colh,CW,min(f.height,(i+1)*colh)))
        if part.height<=0: continue
        x=gx+i*(CW+G); d.rounded_rectangle((x-2,y2-2,x+CW+2,y2+part.height+2),10,outline=LINE,width=2); im.paste(part,(x,y2))
im.save('contact-sheet-zh.png',optimize=True); print(im.size)
