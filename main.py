# Shiba Barista Latte Art Sprint - variant A
# CHOSEN of 3: biggest Shiba + cup, clearest spout->heart pour, tongue-out focus humor, curled tail visible.
# A close-up pour: big focused Shiba (cap+teal apron, tongue out), pitcher stream into foreground cup with layered heart latte art.
# Pure stdlib rasteriser; deterministic. Writes /output/entry.png (1024x1024).

import zlib, struct, math, os
W = H = 1024
FONT = {
 'A':["010","101","111","101","101"],'B':["110","101","110","101","110"],
 'C':["011","100","100","100","011"],'E':["111","100","110","100","111"],
 'F':["111","100","110","100","100"],'H':["101","101","111","101","101"],
 'I':["111","010","010","010","111"],'L':["100","100","100","100","111"],
 'M':["101","111","111","101","101"],'N':["101","111","111","111","101"],
 'O':["010","101","101","101","010"],'P':["110","101","110","100","100"],
 'R':["110","101","110","101","101"],'S':["011","100","010","001","110"],
 'T':["111","010","010","010","010"],'U':["101","101","101","101","111"],
 'W':["101","101","111","111","101"],' ':["000","000","000","000","000"],
 '$':["011","110","010","011","110"],'2':["110","001","010","100","111"],
}
def C(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
INK=C("38251a"); ORANGE=C("e08a3c"); ORANGE2=C("c46a24"); CREAM=C("fff3dd")
WHITE=C("fffdf6"); TEAL=C("1f7a72"); TEAL2=C("155e58"); BROWN=C("6b3f22")
COFFEE=C("7a4a26"); COFFEE2=C("9a6535"); STEEL=C("c9d2d8"); STEEL2=C("8fa3ad")
PINK=C("f2a7a0"); WOOD=C("a9744a"); WOOD2=C("8a5a36"); RED=C("d9534f")
GOLD=C("f2b84b"); SAGE=C("b7c9a8")
class Canvas:
    def __init__(self): self.px=bytearray(W*H*3)
    def setp(self,x,y,c):
        if 0<=x<W and 0<=y<H:
            i=(y*W+x)*3; self.px[i:i+3]=bytes(c)
    def rect(self,x0,y0,x1,y1,c):
        x0,y0,x1,y1=max(0,int(x0)),max(0,int(y0)),min(W,int(x1)),min(H,int(y1))
        if x1<=x0 or y1<=y0: return
        row=bytes(c)*(x1-x0)
        for y in range(y0,y1):
            i=(y*W+x0)*3; self.px[i:i+len(row)]=row
    def ell(self,cx,cy,rx,ry,c):
        for y in range(int(cy-ry),int(cy+ry)+1):
            t=(y-cy)/ry if ry else 0
            if abs(t)>1: continue
            dx=int(rx*math.sqrt(max(0,1-t*t)))
            self.rect(cx-dx,y,cx+dx+1,y+1,c)
    def circ(self,cx,cy,r,c): self.ell(cx,cy,r,r,c)
    def rell(self,cx,cy,rx,ry,deg,c):
        a=math.radians(deg); ca,sa=math.cos(a),math.sin(a); R=int(max(rx,ry))+2
        for y in range(int(cy-R),int(cy+R)+1):
            for x in range(int(cx-R),int(cx+R)+1):
                dx,dy=x-cx,y-cy
                u=dx*ca+dy*sa; v=-dx*sa+dy*ca
                if (u/rx)**2+(v/ry)**2<=1: self.setp(x,y,c)
    def poly(self,pts,c):
        miny=int(min(p[1] for p in pts)); maxy=int(max(p[1] for p in pts))
        n=len(pts)
        for y in range(miny,maxy+1):
            xs=[]
            for i in range(n):
                x0,y0=pts[i]; x1,y1=pts[(i+1)%n]
                if (y0<=y<y1) or (y1<=y<y0):
                    xs.append(x0+(y-y0)*(x1-x0)/(y1-y0))
            xs.sort()
            for i in range(0,len(xs)-1,2):
                self.rect(int(xs[i]),y,int(xs[i+1])+1,y+1,c)
    def tri(self,p1,p2,p3,c): self.poly([p1,p2,p3],c)
    def line(self,x0,y0,x1,y1,w,c):
        n=max(int(abs(x1-x0)),int(abs(y1-y0)),1)
        for i in range(n+1):
            self.circ(int(x0+(x1-x0)*i/n),int(y0+(y1-y0)*i/n),w,c)
    def curve(self,pts,w,c):
        for i in range(len(pts)-1): self.line(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],w,c)
    def arc(self,cx,cy,rx,ry,a0,a1,w,c):
        steps=max(24,int(abs(a1-a0)))
        for i in range(steps+1):
            t=math.radians(a0+(a1-a0)*i/steps)
            self.circ(int(cx+rx*math.cos(t)),int(cy+ry*math.sin(t)),w,c)
    def rrect(self,x0,y0,x1,y1,r,c):
        self.rect(x0+r,y0,x1-r,y1,c); self.rect(x0,y0+r,x1,y1-r,c)
        for cx,cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]: self.circ(cx,cy,r,c)
    def heart(self,cx,cy,s,c,sy=1.0):
        pts=[]
        for i in range(72):
            t=2*math.pi*i/72
            x=16*math.sin(t)**3
            y=13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)
            pts.append((cx+x*s,cy-y*s*sy))
        self.poly(pts,c)
    def text(self,s,cx,y,scale,c):
        tw=sum(4*scale for _ in s)-scale; x=cx-tw//2
        for ch in s:
            g=FONT.get(ch,FONT[' '])
            for r,row in enumerate(g):
                for ci,v in enumerate(row):
                    if v=='1': self.rect(x+ci*scale,y+r*scale,x+(ci+1)*scale-2,y+(r+1)*scale-2,c)
            x+=4*scale
    def pawprint(self,cx,cy,s,c):
        self.ell(cx,cy,int(16*s),int(12*s),c)
        for dx,dy in [(-20,-14),(-7,-20),(7,-20),(20,-14)]:
            self.circ(int(cx+dx*s),int(cy+dy*s),int(7*s),c)
    def png(self):
        raw=b"".join(b"\x00"+bytes(self.px[y*W*3:(y+1)*W*3]) for y in range(H))
        def chunk(t,d):
            k=t+d; return struct.pack(">I",len(d))+k+struct.pack(">I",zlib.crc32(k)&0xffffffff)
        return (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2,0,0,0))
                +chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b""))

def lamps(d,xs,y=0):
    for x in xs:
        d.line(x,y,x,y+92,4,INK)
        d.poly([(x-58,y+150),(x+58,y+150),(x+28,y+88),(x-28,y+88)],TEAL2)
        d.circ(x,y+158,20,GOLD); d.ell(x,y+170,72,16,C("ffe9b0"))

def shiba_head(d,cx,cy,r,cap=True,look=1,tongue=False):
    # pointy ears (dark outline pass, then fill, then cream inner)
    for s in (-1,1):
        d.tri((cx+s*r*0.82,cy-r*0.42),(cx+s*r*0.72,cy-r*1.28),(cx+s*r*0.18,cy-r*0.78),INK)
        d.tri((cx+s*r*0.76,cy-r*0.46),(cx+s*r*0.68,cy-r*1.18),(cx+s*r*0.24,cy-r*0.76),ORANGE)
        d.tri((cx+s*r*0.64,cy-r*0.58),(cx+s*r*0.60,cy-r*0.98),(cx+s*r*0.36,cy-r*0.72),PINK)
    d.ell(cx,cy,r+7,int(r*0.92)+7,INK)
    d.ell(cx,cy,r,int(r*0.92),ORANGE)
    # cream cheeks + muzzle (shiba urajiro)
    d.ell(cx-r*0.52,cy+r*0.34,int(r*0.42),int(r*0.40),CREAM)
    d.ell(cx+r*0.52,cy+r*0.34,int(r*0.42),int(r*0.40),CREAM)
    d.ell(cx+look*r*0.10,cy+r*0.42,int(r*0.52),int(r*0.40),CREAM)
    # cream brow spots
    d.ell(cx-r*0.38,cy-r*0.34,int(r*0.15),int(r*0.09),CREAM)
    d.ell(cx+r*0.38,cy-r*0.34,int(r*0.15),int(r*0.09),CREAM)
    # focused eyes looking toward the pour
    for s in (-1,1):
        ex=cx+s*r*0.38
        d.ell(ex,cy-r*0.08,int(r*0.13),int(r*0.16),INK)
        d.circ(int(ex+look*r*0.05),int(cy-r*0.14),max(3,int(r*0.045)),WHITE)
        d.line(ex-r*0.16,cy-r*0.30,ex+r*0.14,cy-r*0.24,max(3,int(r*0.035)),INK)  # determined brow
    # nose + mouth
    nx=cx+look*r*0.10
    d.ell(nx,cy+r*0.30,int(r*0.16),int(r*0.11),INK)
    d.ell(nx-r*0.05,cy+r*0.26,int(r*0.05),int(r*0.035),WHITE)
    d.line(nx,cy+r*0.40,nx,cy+r*0.50,max(3,int(r*0.03)),INK)
    d.arc(nx-r*0.13,cy+r*0.46,int(r*0.13),int(r*0.10),20,160,max(3,int(r*0.03)),INK)
    d.arc(nx+r*0.13,cy+r*0.46,int(r*0.13),int(r*0.10),20,160,max(3,int(r*0.03)),INK)
    if tongue:
        d.ell(nx+r*0.16,cy+r*0.58,int(r*0.11),int(r*0.16),PINK)
        d.line(nx+r*0.16,cy+r*0.48,nx+r*0.16,cy+r*0.68,3,RED)
    # blush
    d.ell(cx-r*0.66,cy+r*0.16,int(r*0.13),int(r*0.07),PINK)
    d.ell(cx+r*0.66,cy+r*0.16,int(r*0.13),int(r*0.07),PINK)
    if cap:
        d.ell(cx,cy-r*0.72,int(r*0.86),int(r*0.42),TEAL)
        d.rect(cx-r*0.86,cy-r*0.74,cx+r*0.86,cy-r*0.58,TEAL)
        d.ell(cx+look*r*0.55,cy-r*0.56,int(r*0.55),int(r*0.13),TEAL2)  # brim toward cup
        d.circ(cx,cy-r*1.10,max(6,int(r*0.08)),GOLD)
        d.pawprint(cx-r*0.42,cy-r*0.78,r/260,CREAM)

def curled_tail(d,cx,cy,r):
    # spiral curl: cream tip inside orange ring
    for i in range(90):
        t=i/90*math.pi*3.4; rr=r*(1-i/90*0.62)
        d.circ(int(cx+rr*math.cos(t)),int(cy+rr*math.sin(t)),int(r*0.30),ORANGE)
    for i in range(40,90):
        t=i/90*math.pi*3.4; rr=r*(1-i/90*0.62)
        d.circ(int(cx+rr*math.cos(t)),int(cy+rr*math.sin(t)),int(r*0.17),CREAM)

def pitcher(d,cx,cy,s,tilt=-1):
    # steel milk pitcher, spout on tilt side pointing down; returns spout tip
    d.poly([(cx-72*s,cy-78*s),(cx+72*s,cy-78*s),(cx+52*s,cy+88*s),(cx-52*s,cy+88*s)],INK)
    d.poly([(cx-64*s,cy-72*s),(cx+64*s,cy-72*s),(cx+45*s,cy+80*s),(cx-45*s,cy+80*s)],STEEL)
    d.ell(cx,cy-72*s,int(64*s),int(17*s),STEEL2)
    d.ell(cx,cy-72*s,int(50*s),int(12*s),WHITE)  # milk surface
    d.poly([(cx-58*s,cy-30*s),(cx-30*s,cy-30*s),(cx-24*s,cy+72*s),(cx-42*s,cy+72*s)],WHITE)  # shine
    # spout
    sx=cx+tilt*64*s
    d.tri((sx,cy-70*s),(sx+tilt*52*s,cy-38*s),(sx,cy-8*s),STEEL2)
    # handle opposite side
    d.arc(cx-tilt*70*s,cy+2*s,int(38*s),int(52*s),-80,80,int(10*s),STEEL2)
    return (sx+tilt*50*s,cy-36*s)

def cup(d,cx,cy,rx,ry,body_h,heart_s=None,rosetta=False):
    # saucer
    d.ell(cx,cy+body_h+26,rx+58,42,INK); d.ell(cx,cy+body_h+20,rx+52,38,WHITE)
    d.ell(cx,cy+body_h+20,rx+10,26,TEAL)
    # handle right
    d.arc(cx+rx+8,cy+body_h//2,52,int(body_h*0.34),-85,85,17,INK)
    d.arc(cx+rx+8,cy+body_h//2,52,int(body_h*0.34),-85,85,11,WHITE)
    # body
    d.poly([(cx-rx,cy),(cx+rx,cy),(cx+rx-46,cy+body_h),(cx-rx+46,cy+body_h)],INK)
    d.poly([(cx-rx+8,cy+4),(cx+rx-8,cy+4),(cx+rx-50,cy+body_h-6),(cx-rx+50,cy+body_h-6)],WHITE)
    d.poly([(cx-rx+38,cy+body_h*0.55),(cx+rx-38,cy+body_h*0.55),
            (cx+rx-54,cy+body_h-14),(cx-rx+54,cy+body_h-14)],TEAL)
    d.pawprint(cx,cy+int(body_h*0.74),1.5,CREAM)
    # coffee surface + latte art
    d.ell(cx,cy,rx,ry,INK); d.ell(cx,cy,rx-8,ry-6,COFFEE)
    d.ell(cx,cy,rx-34,ry-16,COFFEE2)
    if rosetta:
        d.line(cx,cy+ry-26,cx,cy-ry+24,7,CREAM)
        for i,dy in enumerate(range(-ry+38,ry-30,26)):
            wdt=rx-60-i*8
            d.rell(cx-wdt//2,cy+dy,wdt//2,11,-32,CREAM)
            d.rell(cx+wdt//2,cy+dy,wdt//2,11,32,CREAM)
        d.heart(cx,cy-ry+30,1.5,CREAM,sy=0.55)
    elif heart_s:
        d.heart(cx,cy+4,heart_s,CREAM,sy=0.52)
        d.heart(cx,cy+4,heart_s*0.55,COFFEE2,sy=0.52)
        d.heart(cx,cy+4,heart_s*0.30,CREAM,sy=0.52)

def steam(d,x,y):
    for dx in (-46,0,46):
        pts=[(x+dx+int(16*math.sin(t/22)),y-t) for t in range(0,110,14)]
        d.curve(pts,6,C("d8e6e2"))

def beans(d,pts):
    for x,y,a in pts:
        d.rell(x,y,17,11,a,BROWN)
        d.line(x-11,y,x+11,y,3,INK)

def render():
    d=Canvas()
    d.rect(0,0,W,H,C("f6e3c2")); d.rect(0,0,W,760,C("f9ecd2"))
    # window arch left-top + sun
    d.rrect(56,84,330,430,36,WHITE); d.rrect(76,104,310,410,28,C("bfe0ea"))
    d.circ(238,196,44,GOLD); d.rect(186,104,200,410,WHITE); d.rect(76,248,310,262,WHITE)
    # sign board top right
    d.rrect(648,70,976,196,18,INK); d.rrect(660,82,964,184,14,C("33413a"))
    d.text("LATTE ART",812,104,9,CREAM); d.heart(812,168,1.15,PINK,sy=0.8)
    lamps(d,[470])
    # counter
    d.rect(0,806,W,H,WOOD); d.rect(0,806,W,838,WOOD2)
    for x in range(0,W,170): d.rect(x,838,x+5,H,WOOD2)
    curled_tail(d,128,700,86)
    # body + apron
    d.ell(368,760,238,232,INK); d.ell(368,752,230,224,ORANGE)
    d.ell(368,800,150,150,CREAM)
    d.poly([(252,600),(484,600),(528,964),(208,964)],INK)
    d.poly([(262,608),(474,608),(516,956),(220,956)],TEAL)
    d.rect(262,608,474,646,TEAL2)
    d.rrect(316,792,420,892,14,TEAL2); d.pawprint(368,846,1.4,CREAM)
    d.line(300,608,330,520,16,TEAL2); d.line(436,608,406,520,16,TEAL2)
    d.rrect(284,668,368,706,8,CREAM); d.text("PAW",326,676,5,TEAL2)
    # resting paw on counter
    d.line(250,760,168,836,34,ORANGE); d.ell(158,846,46,30,CREAM)
    for dx in (-24,0,24): d.line(158+dx,826,158+dx,848,4,INK)
    shiba_head(d,368,372,196,cap=True,look=1,tongue=True)
    # arm reaching to pitcher
    d.line(520,680,676,566,40,INK); d.line(520,680,676,566,32,ORANGE)
    # cup foreground right (drawn before stream/pitcher paw overlap)
    cup(d,688,792,178,52,150,heart_s=4.6)
    tip=pitcher(d,760,566,1.12,tilt=-1)
    # milk stream: spout tip -> heart centre, white with steel edge
    pts=[(634,528),(640,604),(656,692),(678,784)]
    d.curve(pts,10,STEEL2); d.curve(pts,7,WHITE)
    d.ell(682,788,26,9,WHITE)
    # paw gripping pitcher handle side
    d.ell(682,560,44,36,INK); d.ell(682,560,38,30,CREAM)
    for dy in (-16,0,16): d.line(656,560+dy,682,560+dy,4,INK)
    beans(d,[(120,940,20),(170,968,-15),(920,950,30),(958,918,-25)])
    return d.png()

def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(render())
if __name__ == "__main__":
    main()
