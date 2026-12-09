# -*- coding: utf-8 -*-
"""生商君书 APK 图标：纸底 + 朱双圈 + 墨「鞅」 + 朱印「潤澤」。与系列图标同构。"""
import os
from PIL import Image, ImageDraw, ImageFont
FONT = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
FONT_KAI = "/usr/share/fonts/truetype/arphic/ukai.ttc"
PAPER=(247,244,238); INK=(43,39,35); ZHU=(163,72,54); SEAL=(161,72,54)
DENS={"mdpi":108,"hdpi":162,"xhdpi":216,"xxhdpi":324,"xxxhdpi":432}
DENS_L={"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}
OUT="dist/apk-shangjunshu/app/src/main/res"
def draw(size, bg=None):
    ss=4; W=size*ss; k=W/432.0
    img=Image.new("RGBA",(W,W),(bg+(255,)) if bg else (0,0,0,0))
    d=ImageDraw.Draw(img); cx=cy=W/2
    def circle(r,w): d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=ZHU+(255,),width=max(1,int(w)))
    circle(153.5*k,4.6*k); circle(142.0*k,2.4*k)
    fs=int(128*k); f=ImageFont.truetype(FONT,fs,index=0)
    bbox=d.textbbox((0,0),"鞅",font=f); tw,th=bbox[2]-bbox[0],bbox[3]-bbox[1]
    d.text((cx-tw/2-bbox[0],cy-th/2-bbox[1]+2*k),"鞅",font=f,fill=INK+(255,))
    s0=55*k; x0,y0=cx+105*k,cy+95*k
    d.rectangle([x0,y0,x0+s0,y0+s0],fill=SEAL+(255,))
    fk=ImageFont.truetype(FONT_KAI,int(19*k),index=0)
    for i,ch in enumerate("潤澤"):
        bb=d.textbbox((0,0),ch,font=fk); w2=bb[2]-bb[0]
        d.text((x0+s0/2-w2/2-bb[0],y0+5*k+i*23*k-bb[1]),ch,font=fk,fill=PAPER+(255,))
    return img.resize((size,size),Image.LANCZOS)
def main():
    for dens,s in DENS.items():
        p=f"{OUT}/mipmap-{dens}"; os.makedirs(p,exist_ok=True)
        draw(s).save(f"{p}/ic_launcher.png"); draw(s,PAPER).save(f"{p}/ic_launcher_background.png")
        fg=Image.new("RGBA",(s,s),(0,0,0,0)); core=draw(int(s*0.66))
        fg.paste(core,((s-core.width)//2,(s-core.height)//2),core); fg.save(f"{p}/ic_launcher_foreground.png")
    for dens,s in DENS_L.items():
        p=f"{OUT}/mipmap-{dens}"; os.makedirs(p,exist_ok=True); draw(s).save(f"{p}/ic_launcher_round.png")
    print("图标已出：",OUT)
if __name__=="__main__": main()
