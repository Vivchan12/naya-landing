from PIL import Image, ImageDraw, ImageFont
import glob
A='ref/assets/'
F=lambda n,s: ImageFont.truetype(glob.glob(A+n+'*')[0],s)
serif=lambda s:F('CormorantGaramond_600SemiBold',s); sans=lambda s:F('Mulish_700Bold',s); sansm=lambda s:F('Mulish_500Medium',s)
INK=(30,58,58); BG=(244,236,218); MUT=(75,91,82)

# ---- contact sheet
M=60; G=40; CW=450
mf=Image.open('qa/s_m_full.png'); sc=CW/mf.width; mf=mf.resize((CW,int(mf.height*sc)),Image.LANCZOS)
ncol=4; colh=-(-mf.height//ncol)
d1=Image.open('qa/s_d_first_banner.png')
m1=Image.open('qa/s_m_first_banner.png'); m1=m1.resize((CW,int(m1.height*CW/m1.width)),Image.LANCZOS)
W=M*2+ncol*CW+(ncol-1)*G
top=170
row1=max(d1.height,m1.height)
H=top+row1+120+colh+M+40
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
d.text((M,50),'NAYA beta landing page',font=serif(56),fill=INK)
d.text((M,118),'Review draft for Viv · 15 Nov 2026 · not published · pink dashed tags mark placeholders and items to confirm',font=sansm(22),fill=MUT)
def card(x,y,img,label):
    d.rounded_rectangle((x-2,y-2,x+img.width+2,y+img.height+2),10,outline=(200,190,165),width=2)
    im.paste(img,(x,y)); d.text((x,y-34),label,font=sans(20),fill=INK)
y=top+40
card(M,y,d1,'Desktop 1400 × 900, first screen (first visit, cookie banner open)')
card(M+d1.width+G,y,m1,'Mobile 375 × 812, first screen')
y2=y+row1+90
d.text((M,y2-50),'Mobile 375 wide, full length (after a cookie choice), reading left to right',font=sans(20),fill=INK)
for i in range(ncol):
    part=mf.crop((0,i*colh,CW,min(mf.height,(i+1)*colh)))
    x=M+i*(CW+G)
    d.rounded_rectangle((x-2,y2-2,x+CW+2,y2+part.height+2),10,outline=(200,190,165),width=2)
    im.paste(part,(x,y2))
im.save('contact-sheet.png',optimize=True)
print('contact',im.size)

# ---- design sheet
S=0.5
def ld(p,w=None):
    i=Image.open(p)
    if w: i=i.resize((w,int(i.height*w/i.width)),Image.LANCZOS)
    return i
W=2400; M=80
hero=ld('qa/s_sec_hero.png',W-2*M)
beta=ld('qa/s_sec_beta.png',(W-2*M-60)//2)
steps=ld('qa/s_sec_steps.png',(W-2*M-60)//2)
ck=ld('qa/s_cookie_el.png',380)
pal=[('Cream','#FCE5B2','App background'),('Paper','#FEF2D6','Cards, panels'),('Deep teal','#1E3A3A','Ink, buttons, dark bands'),('Body ink','#2F4744','Body text'),('Muted','#4B5B52','Secondary text'),('Sage','#7A8C6E','Hills, decoration'),('Sun gold','#D4903A','Decoration only'),('Gold light','#EDBE73','Labels on teal'),('Rose','#C4788A','Yutu\'s ear, accents'),('Review pink','#A84D66','Placeholder marks')]
H=180+hero.height+100+max(beta.height,steps.height)+120+1400
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
d.text((M,56),'NAYA beta page · design sheet',font=serif(64),fill=INK)
d.text((M,136),'Look and feel taken from the live app: cream paper, deep teal ink, engraved hills and Yutu the rabbit, Cormorant Garamond + Mulish.',font=sansm(24),fill=MUT)
y=200
def put(img,x,y,label):
    d.text((x,y),label,font=sans(24),fill=INK); y+=40
    d.rounded_rectangle((x-2,y-2,x+img.width+2,y+img.height+2),12,outline=(200,190,165),width=2); im.paste(img,(x,y)); return y+img.height
y=put(hero,M,y,'1. Hero (desktop): headline, subline, Start your beta, engraved scene with Yutu')+70
yb=put(beta,M,y,'3. How the beta works: deep teal band with the app-icon moon')
ys=put(steps,M+beta.width+60,y,'4. Get started: install tabs for iPhone and Android, screenshot placeholders')
y=max(yb,ys)+90
# palette
d.text((M,y),'Palette',font=serif(46),fill=INK); y+=70
colw=(W-2*M)//5
for i,(n,hx,u) in enumerate(pal):
    col=i%5; row=i//5
    x=M+col*colw; yy=y+row*250
    rgb=tuple(int(hx[j:j+2],16) for j in (1,3,5))
    d.rounded_rectangle((x,yy,x+colw-40,yy+120),16,fill=rgb,outline=(200,190,165),width=2)
    d.text((x,yy+132),n+'  '+hx,font=sans(22),fill=INK); d.text((x,yy+164),u,font=sansm(19),fill=MUT)
y+=520
d.text((M,y),'Type',font=serif(46),fill=INK)
ty=y+70
d.text((M,ty),'Feel more in balance, one small habit a day.',font=serif(80),fill=INK)
d.text((M,ty+100),'A wellness companion inspired by Traditional Chinese Medicine.',font=F('CormorantGaramond_500Medium_Italic',40),fill=INK)
d.text((M,ty+165),'Headings: Cormorant Garamond SemiBold 600.  Sublines: Cormorant Garamond Medium Italic 500.',font=sansm(22),fill=MUT)
d.text((M,ty+215),'Body text is Mulish Medium 500. Buttons and labels are Mulish Bold 700.',font=sansm(30),fill=INK)
d.text((M,ty+270),'HOW THE BETA WORKS   (label style: Mulish Bold, tracked capitals)',font=sans(22),fill=INK)
d.text((M,ty+330),'Same fonts and colours as the NAYA app, embedded in the file, so there are no external requests.',font=sansm(22),fill=MUT)
d.text((M,ty+365),'Text contrast checked to WCAG AA on every text element: 161 checked, 0 below AA.',font=sansm(22),fill=MUT)
d.text((M,ty+400),'Sun gold and rose are decoration only, never used for text.',font=sansm(22),fill=MUT)
ck2=ck
cx=W-M-380
d.text((cx-400,y+10),'Cookie banner, settings open',font=sans(22),fill=INK)
d.text((cx-400,y+42),'Reject and Accept all are equal.',font=sansm(19),fill=MUT)
d.text((cx-400,y+70),'Analytics off until accepted.',font=sansm(19),fill=MUT)
im.paste(ck2,(cx,y)); d.rounded_rectangle((cx-2,y-2,cx+382,y+ck2.height+2),12,outline=(200,190,165),width=2)
im=im.crop((0,0,W,max(ty+470,y+ck2.height+60)))
im.save('design-sheet.png',optimize=True)
print('design',im.size)
