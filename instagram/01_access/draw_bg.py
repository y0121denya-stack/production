from PIL import Image,ImageDraw,ImageFilter
import numpy as np, random, math
random.seed(4); np.random.seed(4)
S=2; W,H=1080*S,1086*S
im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
L=lambda x,y:(x*1.03*S,(y*.627-110)*S)
R=lambda x,y:((830+(x-1145)*.55)*S,(y*.627-110)*S)
G1=(192,192,192,255);G2=(228,228,228,255);W_=(255,255,255,255);K=(0,0,0,255)
def fill(T,p,c): d.polygon([T(*q) for q in p],fill=c)
def line(T,p,w=2.6,taper=True):
    q=[T(*a) for a in p]; pts=[]
    for a,b in zip(q,q[1:]):
        n=max(2,int(math.dist(a,b)/3)); pts+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
    n=len(pts); f1,f2=random.random()*6,random.random()*6
    for i,(x,y) in enumerate(pts):
        t=i/n; r=w*S/2*(1+.22*math.sin(i*.06+f1)+random.uniform(-.1,.1))
        if taper: r*=min(1,.35+6*min(t,1-t))
        x+=1.1*math.sin(i*.035+f2); y+=1.1*math.sin(i*.03+f1)
        d.ellipse((x-r,y-r,x+r,y+r),fill=K)
def shape(T,p,c,w=2.6): fill(T,p,c); line(T,p+[p[0]],w,False)
def curve(a,b,c,n=24): return [((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]) for t in [i/n for i in range(n+1)]]
def stip(T,x0,y0,x1,y1,dens=.3,c=(150,150,150,255)):
    a,b=T(x0,y0),T(x1,y1); w,h=int(b[0]-a[0]),int(b[1]-a[1])
    m=Image.fromarray((np.random.rand(h//2,w//2)<dens).astype(np.uint8)*255).resize((w,h),0)
    e=Image.new('L',(w,h),0); ImageDraw.Draw(e).rectangle((14,14,w-14,h-14),fill=255); e=e.filter(ImageFilter.GaussianBlur(9))
    m=Image.fromarray((np.asarray(m)*(np.random.rand(h,w)<np.asarray(e)/255)).astype(np.uint8))
    im.paste(Image.new('RGBA',(w,h),c),(int(a[0]),int(a[1])),m)
# 地面
d.rectangle((0,int(690*S),W,H),fill=W_)
# 左隣の建物
fill(L,[(-10,100),(260,100),(260,1330),(-10,1330)],W_)
fill(L,[(112,100),(225,100),(215,470),(112,470)],G2)
fill(L,[(0,850),(150,850),(140,1010),(0,1010)],G2)
stip(L,120,300,260,900,.16)
def win(x0,y0,x1,y1):
    shape(L,[(x0,y0),(x1,y0+4),(x1-3,y1),(x0-4,y1)],W_,2.8)
    mx=(x0+x1)/2; line(L,[(mx,y0),(mx-2,y1)],2.2); line(L,[(mx+6,y0),(mx+4,y1)],1.4)
    fill(L,[(x0+4,y0+8),(mx-6,y0+8),(x0+4,y0+(y1-y0)*.75)],G2)
    line(L,[(x0+12,y1-18),(x0+36,y1-60)],1.2); line(L,[(mx+16,y1-14),(mx+46,y1-70)],1.2)
win(112,205,222,325); win(64,450,205,570); win(22,712,168,845)
for y in (178,412,660,880): line(L,[(0,y),(238,y+6)],1.8)
def balc(y,w):
    shape(L,[(-12,y-30),(w-26,y),(w-26,y+128),(-12,y+140)],G1,3.2)
    shape(L,[(w-26,y),(w,y+12),(w,y+118),(w-26,y+128)],G2,2.6)
    line(L,[(-10,y-2),(w-28,y+26)],1.4)
balc(235,92); balc(500,48)
shape(L,[(-12,1015),(92,1015),(88,1262),(-12,1262)],G1,3); line(L,[(44,1015),(42,1262)],2); fill(L,[(2,1040),(30,1040),(2,1180)],G2)
line(L,[(232,100),(228,1300)],2.2)
# 右の建物（外階段）
fill(R,[(1130,100),(1545,100),(1600,670),(1645,1330),(1130,1330)],W_)
left=[[(1140,128),(1345,128),(1232,176),(1140,176)],[(1140,300),(1395,298),(1240,373),(1140,373)],[(1140,526),(1372,526),(1245,586),(1140,586)],[(1140,750),(1432,748),(1290,856),(1140,856)]]
right=[[(1325,242),(1458,168),(1474,168),(1478,242)],[(1322,446),(1455,372),(1480,372),(1482,446)],[(1325,672),(1428,585),(1498,583),(1500,672)]]
for p in left+right: shape(R,p,G1,2.6)
for p in left: fill(R,[(p[0][0]+5,p[0][1]+34),(p[0][0]+80,p[0][1]+34),(p[0][0]+60,p[2][1]-5),(p[0][0]+5,p[2][1]-5)],G2)
for a,b in [((1140,100),(1470,92)),((1140,246),(1490,242)),((1140,452),(1505,448)),((1140,680),(1520,676))]: line(R,[a,b],2)
for a,b in [((1325,205),(1470,120)),((1318,410),(1478,322)),((1322,632),(1500,522))]: line(R,[a,b],1.8)
line(R,[(1472,100),(1500,500),(1526,840),(1532,1085)],3); line(R,[(1545,100),(1592,640),(1640,1240)],4.4)
for y in (242,448,676,952): line(R,curve((1490+(y-242)*.05,y),(1540,y+14),(1560+(y-242)*.08,y)),1.6)
stip(R,1545,180,1640,1000,.0)
stip(R,1500,180,1572,800,.2)
# 下の階段と入口
fill(R,[(1410,905),(1524,846),(1532,1085),(1420,1085)],G2)
line(R,[(1284,980),(1522,846)],3.4); line(R,[(1284,856),(1290,856)],2); line(R,[(1410,908),(1416,1085)],1.8)
shape(R,[(1160,1010),(1255,1010),(1255,1262),(1160,1262)],G1,3); shape(R,[(1178,1062),(1234,1062),(1234,1255),(1178,1255)],G2,2); line(R,[(1206,1062),(1206,1255)],1.6)
can=[(1130,898)]+curve((1130,898),(1262,892),(1282,922))+[(1282,1014)]+curve((1282,1014),(1262,1042),(1130,1040))
shape(R,can,W_,3.4); line(R,curve((1130,912),(1255,906),(1280,934)),1.4)
fill(R,[(1452,1085),(1534,1085),(1640,1290),(1476,1290)],G2)
for i in range(9):
    t=i/8; y=1088+t*196; line(R,[(1452+t*24,y),(1534+t*100,y+2)],2.2 if i%2 else 1.6)
line(R,[(1408,1008),(1452,1105),(1456,1168)],3.6); line(R,[(1408,1008),(1410,1075)],2.6)
line(R,curve((1282,1262),(1440,1290),(1462,1168)),2.8); line(R,curve((1536,1100),(1580,1190),(1700,1230)),3.2)
line(R,[(1140,1292),(1640,1296)],2.4)
# 地面の線
g=lambda x,y:(x*S,y*S)
line(g,[(0,732),(1080,734)],3); line(g,[(0,790),(1080,792)],1.8)
for x in range(-60,1100,120): line(g,[(x+40,734),(x,790)],1.2)

# 元のイラストの植え込みを切り出して足す
src=Image.open('access/shop_illust.png').convert('RGB').crop((0,1660,1370,1999)); a=np.asarray(src).astype(int)
al=np.clip((np.maximum(a[...,0],a[...,1])-a[...,2]-12)*4,0,255).astype(np.uint8)
b=Image.fromarray(np.dstack([a.astype(np.uint8),al]),'RGBA')
def bush(x,y,w,box,flip=False):
    c=b.crop(box); c=c.transpose(0) if flip else c
    c=c.resize((int(w*S),int(w*S*c.height/c.width)),Image.LANCZOS); im.alpha_composite(c,(int(x*S),int(y*S)) ) if x>=0 else im.alpha_composite(c.crop((int(-x*S),0,c.width,c.height)),(0,int(y*S)))
bush(-40,608,270,(150,0,900,339),True)
bush(884,548,112,(560,0,1080,339)); bush(872,584,118,(150,0,700,339),True)
im.resize((W,H)).save('access/bg_draw.png')
