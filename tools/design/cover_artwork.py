"""Rebuild the cover illustration with one camera for its four layers.

Input: the author's selected raster, which stays unchanged. Its routing and silicon
layers are rectified and placed again; the architecture and RTL layers are redrawn,
because their contents were skewed inside their own planes. Conceptual artwork, with
no claim of schematic or implementation accuracy. Needs numpy, Pillow and DejaVu.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re

import numpy as np
from PIL import Image,ImageChops,ImageDraw,ImageFilter,ImageFont

DEST=Path(__file__).resolve().parents[2]/'design/identity'
SRC=DEST/'selected-layered-soc.png'
S=2; OUT=(1536*S,1024*S); FINAL=(2304,1536)

# One camera with a vertical image plane: verticals stay vertical and every layer
# shares both vanishing points. Values fit the corners of the author's composition.
FOCAL,TURN,LENGTH,DEPTH=3981.189,-0.301885,1.231041,0.695267
DISTANCE,OFFSET,HORIZON,HEIGHT,SPACING=4.613962,0.031583,-1174.764,1.552779,0.230993
def corners(layer):
    """Back-left, back-right, front-right and front-left pixels; layer 0 is the top."""
    c,s=math.cos(TURN),math.sin(TURN);result=[]
    for a,b in((-1,1),(1,1),(1,-1),(-1,-1)):
        x=OFFSET+(a*LENGTH*c-b*DEPTH*s)/2; z=DISTANCE+(a*LENGTH*s+b*DEPTH*c)/2
        result.append((768+FOCAL*x/z,HORIZON+FOCAL*(HEIGHT+layer*SPACING)/z))
    return result

# Corners measured in the source; hidden back-left corners extend the visible edges.
SOURCE_QUADS=[None,None,
    [(447.02,412.34),(1360,523),(1252,812),(194,645)],
    [(417.94,601.09),(1370,732),(1260,1022),(176,815)]]
def homo(a,b):
    """Coefficients that map the four points a to b."""
    rows=[];y=[]
    for (x,yy),(u,v) in zip(a,b):
        rows+=[[x,yy,1,0,0,0,-u*x,-u*yy],[0,0,0,x,yy,1,-v*x,-v*yy]]; y+=[u,v]
    return np.append(np.linalg.solve(np.array(rows,float),np.array(y,float)),1)
def rectify(im,quad,w,h):
    return im.transform((w,h),Image.PERSPECTIVE,homo([(0,0),(w,0),(w,h),(0,h)],quad),Image.BICUBIC)

TW,TH=2480,1400
FONTS='/usr/share/fonts/truetype/dejavu/'
font=lambda n,s:ImageFont.truetype(FONTS+n+'.ttf',s)
CY=(77,216,255);LC=(150,240,255);AM=(255,196,30);WH=(240,248,255);NAVY=(3,18,48);BOX=(8,66,128)
def glow(im,draw,rad,gain=1.0): # draw(d) on a black layer, add blurred + sharp
    l=Image.new('RGB',im.size);draw(ImageDraw.Draw(l))
    b=l.filter(ImageFilter.GaussianBlur(rad)).point(lambda v:min(255,int(v*gain)))
    return ImageChops.lighter(ImageChops.add(im,b),l)
def T_(d,xy,t,f,fill,vs=1.45,anchor='m',sp=2): # text stretched along depth so it reads after foreshortening
    b=ImageDraw.Draw(Image.new('L',(1,1))).multiline_textbbox((0,0),t,font=f,align='center',spacing=sp)
    w,h=int(b[2]-b[0])+4,int(b[3]-b[1])+4
    m=Image.new('L',(w,h));ImageDraw.Draw(m).multiline_text((2-b[0],2-b[1]),t,font=f,fill=255,align='center',spacing=sp)
    m=m.resize((w,int(h*vs)),Image.LANCZOS);d._image.paste(fill,(int(xy[0]-w/2),int(xy[1]-m.size[1]/2)),m)
def plate():
    im=Image.new('RGB',(TW,TH),NAVY);d=ImageDraw.Draw(im)
    for x in range(0,TW,40): d.line([(x,0),(x,TH)],fill=(5,30,66),width=2)
    for y in range(0,TH,40): d.line([(0,y),(TW,y)],fill=(5,30,66),width=2)
    return im
def rim(im):
    im=glow(im,lambda d:d.rectangle([0,0,TW-1,TH-1],outline=(0,110,230),width=26),34,1.3)
    ImageDraw.Draw(im).rectangle([0,0,TW-1,TH-1],outline=(120,225,255),width=9);return im
def arrow(d,pts,c,w=9,both=True,double=False,h=24):
    import math
    def head(a,b): # tip at b
        t=math.atan2(b[1]-a[1],b[0]-a[0]);q=lambda r,s:(b[0]-r*math.cos(t)-s*math.sin(t),b[1]-r*math.sin(t)+s*math.cos(t))
        d.polygon([b,q(h*1.5,h*.8),q(h*1.5,-h*.8)],fill=c);return q(h*1.4,0)
    P=list(pts);e=head(P[-2],P[-1]);s=head(P[1],P[0]) if both else P[0];P[0]=s;P[-1]=e
    d.line(P,fill=c,width=20 if double else w,joint='curve')
    if double:d.line(P,fill=NAVY,width=7,joint='curve')
def layer1():
    im=plate()
    def box(d,x,y,w,h,t,s=60,fill=BOX,lw=7,f='DejaVuSans'):
        d.rectangle([x,y,x+w,y+h],fill=fill,outline=WH,width=lw)
        if t:T_(d,(x+w/2,y+h/2),t,font(f,s),WH)
    def draw(d):
        # links first, boxes on top
        arrow(d,[(770,420),(770,235),(505,235)],CY,both=False); T_(d,(640,175),'DDR IF',font('DejaVuSans',54),CY)
        arrow(d,[(930,270),(930,420)],LC,14); arrow(d,[(1270,270),(1270,420)],LC,14)
        arrow(d,[(505,640),(730,640)],LC,double=True)
        arrow(d,[(330,755),(330,865)],LC,14)
        arrow(d,[(730,800),(650,800),(650,1165)],LC,double=True)
        arrow(d,[(1410,590),(1545,590)],AM,double=True)
        arrow(d,[(1410,830),(1700,830),(1700,745)],AM,double=True)
        arrow(d,[(505,1040),(2075,1040)],AM,double=True,h=30)
        arrow(d,[(1000,1030),(1000,905)],LC,double=True,both=False)
        for x in(1000,1650): arrow(d,[(x,1050),(x,1165)],AM,double=True,both=False)
        arrow(d,[(1860,1030),(1860,745)],LC,double=True,both=False)
        ys=[185,390,595,800,1005]
        d.line([(2060,185),(2060,1005)],fill=CY,width=9)
        for y in ys: d.line([(2060,y),(2105,y)],fill=CY,width=9);arrow(d,[(2095,y),(2175,y)],AM,both=False)
        arrow(d,[(2060,595),(1955,595)],AM,both=False)
        for y in ys: d.ellipse([2046,y-14,2074,y+14],fill=LC)
        box(d,120,120,385,230,'DDR\nMemory');box(d,780,120,300,150,'UART');box(d,1120,120,300,150,'SPI')
        box(d,155,525,350,230,'DMA');box(d,155,865,350,260,'GPIO')
        box(d,155,1165,350,150,'Timer/WDT',54)
        box(d,730,420,680,485,'',fill=(10,78,150),lw=9);T_(d,(1070,520),'CPU',font('DejaVuSans-Bold',96),WH,1.3)
        box(d,785,630,270,180,'I-Cache',56,lw=5);box(d,1085,630,270,180,'D-Cache',56,lw=5)
        box(d,1545,440,410,305,'Interrupt\nController')
        box(d,550,1165,300,150,'ROM');box(d,890,1165,300,150,'SRAM');box(d,1230,1165,560,150,'Peripheral Bridge',58)
        for y,t in zip(ys,['I2C','CAN','USB','ETH','PCIe']): box(d,2175,y-68,225,136,t)
        d.rectangle([1080,995,1560,1085],fill=NAVY);T_(d,(1320,1040),'AMBA AXI Bus',font('DejaVuSans-Bold',58),AM,1.35)
    return rim(glow(im,draw,14,.45))
def layer2():
    im=plate()
    A='''module dot_product #(
  parameter int WIDTH = 32,
  parameter int N = 256
) (
  input  logic clk,
  input  logic rst_n,
  input  logic [WIDTH-1:0] a,
  input  logic [WIDTH-1:0] b,
  output logic [WIDTH-1:0] y,
  output logic valid
);
  // ...
endmodule'''.split('\n')
    B='''module controller (
  input  logic clk,
  input  logic rst_n,
  input  logic start,
  output logic done
);
  typedef enum logic [1:0] {
    IDLE, LOAD, COMPUTE, WRITE
  } state_t;
  state_t state, next_state;

  // ...
endmodule'''.split('\n')
    kw={'module','parameter','input','output','typedef','enum','endmodule'}
    f=font('DejaVuSansMono-Bold',50);cw=f.getlength('M')
    def put(d,x,y,t,c):
        w=int(f.getlength(t))+4;m=Image.new('L',(w,74));ImageDraw.Draw(m).text((1,0),t,font=f,fill=255)
        m=m.resize((w,int(74*1.28)),Image.LANCZOS);d._image.paste(c,(int(x),int(y)-8),m)
    def draw(d):
        for x0,L in((165,A),(1345,B)):
            for i,t in enumerate(L):
                y=215+i*84; put(d,x0+cw*2-f.getlength(str(i+1)),y,str(i+1),(0,190,220))
                for m in re.finditer(r'//.*|\w+|[^\w\s]+',t):
                    w=m[0];c=AM if w in kw else (150,170,190) if w[0]=='/' else CY if w[0].isalpha() or w[0]=='_' else WH
                    put(d,x0+cw*3.2+m.start()*cw,y,w,c)
        for y in range(190,TH-70,34): d.line([(1262,y),(1262,y+18)],fill=WH,width=6)
    return rim(glow(im,draw,12,.4))
def layer3():
    src=rectify(Image.open(SRC).convert('RGB'),SOURCE_QUADS[2],1500,640); k=1500/1280 # measured on a 1280-pixel proof
    P=lambda x,y:(x*k,(y-563)*k)
    q=[P(46,768),P(1253,725),P(1253,1068),P(55,1057)]
    m=95; big=src.resize((4500,1920),Image.LANCZOS);q=[(x*3,y*3) for x,y in q]
    cw,ch=TW-2*m,TH-2*m
    c=big.transform((cw,ch),Image.PERSPECTIVE,homo([(0,0),(cw,0),(cw,ch),(0,ch)],q),Image.BICUBIC)
    im=plate();im.paste(c,(m,m));return rim(im)
def layer4():
    im=Image.open(SRC).convert('RGB').resize((1536*3,1024*3),Image.LANCZOS);q=[(x*3,y*3) for x,y in SOURCE_QUADS[3]]
    t=im.transform((TW,TH),Image.PERSPECTIVE,homo([(0,0),(TW,0),(TW,TH),(0,TH)],q),Image.BICUBIC)
    cut=int(TH*.385) # rows above this are hidden behind layer 3 in the original: rebuild them by mirroring visible rows
    core=t.crop((0,cut,TW,cut+230)); 
    y=cut
    while y>120: core=core.transpose(Image.FLIP_TOP_BOTTOM);y-=230;t.paste(core,(0,y))
    t.paste(t.crop((0,TH-135,TW,TH)).transpose(Image.FLIP_TOP_BOTTOM),(0,0))
    ImageDraw.Draw(t).rectangle([0,0,TW-1,TH-1],outline=(90,210,255),width=7);return t
def proj(i,u,v): # u along width, v from back to front, on layer i
    c=corners(i);h=homo([(0,0),(1,0),(1,1),(0,1)],c);z=h[6]*u+h[7]*v+1
    return (h[0]*u+h[1]*v+h[2])/z*S,(h[3]*u+h[4]*v+h[5])/z*S
def canvas(im,i):
    q=[(x*S,y*S) for x,y in corners(i)]
    # supersample for clean edges
    big=T[i].transform(OUT,Image.PERSPECTIVE,homo(q,[(0,0),(TW,0),(TW,TH),(0,TH)]),Image.BICUBIC)
    M=Image.new('L',(OUT[0]*2,OUT[1]*2));ImageDraw.Draw(M).polygon([(x*2,y*2) for x,y in q],fill=255);M=M.resize(OUT,Image.LANCZOS)
    if i<3: # outer glow of the lit plates
        g=Image.new('RGB',OUT);ImageDraw.Draw(g).line(q+[q[0]],fill=(0,110,240),width=6*S,joint='curve')
        im=ImageChops.add(im,g.filter(ImageFilter.GaussianBlur(7*S)))
    im.paste(big,(0,0),M);return im

def main():
    global T
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,help='write a proof here and leave the maintained artwork alone')
    args=parser.parse_args()
    manifest=json.loads((DEST/'selected-artwork.json').read_text(encoding='utf-8'))
    if hashlib.sha256(SRC.read_bytes()).hexdigest()!=manifest['source_sha256']:
        raise SystemExit('The source illustration differs from its recorded identity')
    T=[layer1(),layer2(),layer3(),layer4()]
    im=Image.new('RGB',OUT)
    for i in(3,2,1,0):
        im=canvas(im,i)
        if i:
            for u,v in((.03,.9),(.965,.12)):
                a=proj(i,u,v);b=proj(i-1,u,v)
                g=Image.new('RGB',OUT);ImageDraw.Draw(g).line([a,b],fill=(255,120,0),width=11*S)
                im=ImageChops.add(im,g.filter(ImageFilter.GaussianBlur(9*S)))
                d=ImageDraw.Draw(im);y=a[1]
                while y>b[1]: d.line([(a[0],y),(a[0],y-6*S)],fill=(255,236,190),width=2*S);y-=9*S
                r=5*S;d.ellipse([a[0]-r*1.6,a[1]-r*.7,a[0]+r*1.6,a[1]+r*.7],fill=(255,225,150))
    im=im.resize(FINAL,Image.LANCZOS)
    target=args.output or DEST/manifest['file']
    im.save(target,optimize=True)
    if not args.output:
        manifest.update(sha256=hashlib.sha256(target.read_bytes()).hexdigest(),width_px=FINAL[0],height_px=FINAL[1])
        (DEST/'selected-artwork.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    main()
