"""Run from anywhere; reads ../images/loftin_matt.JPEG. Artwork for Bowie Research Group Conversations with Matt Loftin.
Usage: python3 conv_art.py showart|og|thumb OUT [--ep "Episode 1" --guest "Natalia Weatherly" --guestimg path]"""
import sys, argparse
from PIL import Image, ImageDraw, ImageFont, ImageOps
NAVY=(27,58,92); GOLD=(201,162,58); WHITE=(255,255,255); GRAY=(176,190,197)
def font(b,s):
    import os
    for d in ["/usr/share/fonts/truetype/liberation","/usr/share/fonts/truetype/dejavu"]:
        for n in (["LiberationSans-Bold.ttf","DejaVuSans-Bold.ttf"] if b else ["LiberationSans-Regular.ttf","DejaVuSans.ttf"]):
            p=os.path.join(d,n)
            if os.path.exists(p): return ImageFont.truetype(p,s)
def circle(img, d, ring, box=None):
    if box: img=img.crop(box)
    img=ImageOps.fit(img,(d,d),Image.LANCZOS)
    m=Image.new("L",(d,d),0); ImageDraw.Draw(m).ellipse((0,0,d-1,d-1),fill=255)
    out=Image.new("RGBA",(d+2*ring,d+2*ring),(0,0,0,0)); dr=ImageDraw.Draw(out)
    dr.ellipse((0,0,d+2*ring-1,d+2*ring-1),fill=GOLD)
    out.paste(img,(ring,ring),m); return out
def ctext(dr,W,y,t,f,fill):
    w=dr.textlength(t,font=f); dr.text(((W-w)/2,y),t,font=f,fill=fill)
import os
MATT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","images","loftin_matt.JPEG"); MATTBOX=(500,250,3100,2850)
def showart(out):
    W=3000; im=Image.new("RGB",(W,W),NAVY); dr=ImageDraw.Draw(im)
    c=circle(Image.open(MATT).convert("RGB"),1240,28,MATTBOX)
    im.paste(c,((W-c.width)//2,250),c)
    ctext(dr,W,1660,"Conversations",font(True,330),WHITE)
    ctext(dr,W,2030,"with Matt Loftin",font(True,215),GOLD)
    dr.rectangle((W/2-300,2350,W/2+300,2378),fill=GOLD)
    ctext(dr,W,2470,"Bowie Research Group  |  Amarillo, Texas",font(False,118),GRAY)
    im.save(out,quality=90)
def wide(out,W,H,ep=None,guest=None,gimg=None,gbox=None):
    im=Image.new("RGB",(W,H),NAVY); dr=ImageDraw.Draw(im); s=H/720
    if gimg:
        g=circle(Image.open(gimg).convert("RGB"),int(330*s),int(9*s),gbox); im.paste(g,(int(W-g.width-90*s),int((H-g.height)/2)),g)
        m=circle(Image.open(MATT).convert("RGB"),int(200*s),int(7*s),MATTBOX); im.paste(m,(int(W-g.width-90*s-m.width*0.55),int(H/2+40*s)),m)
    else:
        m=circle(Image.open(MATT).convert("RGB"),int(400*s),int(10*s),MATTBOX); im.paste(m,(int(W-m.width-100*s),int((H-m.height)/2)),m)
    x=int(80*s)
    if ep: dr.text((x,int(150*s)),ep.upper(),font=font(True,int(34*s)),fill=GOLD)
    dr.text((x,int(200*s)),"Conversations",font=font(True,int(96*s)),fill=WHITE)
    dr.text((x,int(310*s)),"with Matt Loftin",font=font(True,int(60*s)),fill=GOLD)
    if guest: dr.text((x,int(410*s)),guest,font=font(True,int(54*s)),fill=WHITE)
    dr.rectangle((x,int(500*s),x+int(140*s),int(508*s)),fill=GOLD)
    dr.text((x,int(535*s)),"Bowie Research Group  |  Amarillo, Texas",font=font(False,int(30*s)),fill=GRAY)
    im.save(out,quality=90)
if __name__=="__main__":
    a=argparse.ArgumentParser(); a.add_argument("kind"); a.add_argument("out"); a.add_argument("--ep"); a.add_argument("--guest"); a.add_argument("--guestimg"); a.add_argument("--gbox")
    o=a.parse_args()
    if o.kind=="showart": showart(o.out)
    elif o.kind=="og": wide(o.out,1200,630)
    else: wide(o.out,1280,720,o.ep,o.guest,o.guestimg,tuple(map(int,o.gbox.split(","))) if o.gbox else None)
