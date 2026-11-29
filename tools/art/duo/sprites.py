from PIL import Image, ImageDraw
import random, math
random.seed(7)
O='/home/claude/app6/img/prop/'
def px(d,x,y,c): d.point((x,y),fill=c)
# ---- 찻잔 24x18 ----
W,H=24,18; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
ol=(176,74,104,255); pk=(247,166,190,255); pl=(253,206,218,255); pd=(222,120,152,255); gd=(236,190,96,255); tea=(196,120,84,255); wh=(255,240,244,255)
# saucer
d.ellipse((1,12,22,17),fill=ol); d.ellipse((2,12,21,16),fill=pk); d.line((4,13,19,13),fill=pl); d.line((3,16,20,16),fill=pd)
# cup body
for y in range(4,14):
    t=(y-4)/9; hw=int(8-3*t*t)
    d.line((12-hw,y,11+hw,y),fill=pk)
    px(d,12-hw-1,y,ol); px(d,12+hw,y,ol)
    px(d,12-hw,y,pl); px(d,11+hw,y,pd)
d.line((3,3,20,3),fill=ol); d.line((4,4,19,4),fill=gd); d.line((5,5,18,5),fill=tea)
d.line((6,13,17,13),fill=ol)
# handle
d.arc((17,5,23,11),-90,90,fill=ol,width=2); d.arc((18,6,22,10),-90,90,fill=pk)
# heart deco
for x,y in [(9,8),(11,8),(8,9),(9,9),(10,9),(11,9),(12,9),(9,10),(10,10),(11,10),(10,11)]: px(d,x+1,y-1,(255,255,255,255) if (x,y)==(9,8) else (233,96,130,255))
px(d,6,7,wh); px(d,6,8,wh)
im.save(O+'teacup.png')
# ---- 이젤 30x44 ----
W,H=30,44; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
wd=(166,110,70,255); wl=(204,150,96,255); wo=(98,58,40,255)
for a,b in [((7,6),(2,43)),((22,6),(27,43)),((15,2),(15,43))]:
    d.line((a[0]-1,a[1],b[0]-1,b[1]),fill=wo); d.line((a,b),fill=wd); d.line((a[0]+1,a[1],b[0]+1,b[1]),fill=wl)
d.rectangle((2,28,27,30),fill=wo); d.rectangle((2,28,27,29),fill=wl)
# canvas
d.rectangle((4,4,25,27),fill=wo); d.rectangle((5,5,24,26),fill=(255,250,240,255)); d.line((5,26,24,26),fill=(230,218,200,255))
for c,box in [((247,166,190,255),(8,9,13,13)),((120,200,150,255),(15,14,21,19)),((236,190,96,255),(9,17,12,22)),((150,180,240,255),(16,8,20,11))]:
    d.ellipse(box,fill=c)
d.line((14,1,16,1),fill=wo); 
im.save(O+'easel.png')
# ---- 말런이 그린 로망 (서툰 크레용) 64x64 ----
S=64; im=Image.new('RGBA',(S,S),(255,250,242,255)); d=ImageDraw.Draw(im)
def wob(pts,c,w=2,j=.8):
    q=[(x+random.uniform(-j,j),y+random.uniform(-j,j)) for x,y in pts]; d.line(q,fill=c,width=w)
def blob(cx,cy,rx,ry,c,fillc=None,n=22,j=1.6):
    pts=[(cx+(rx+random.uniform(-j,j))*math.cos(t*2*math.pi/n),cy+(ry+random.uniform(-j,j))*math.sin(t*2*math.pi/n)) for t in range(n+1)]
    if fillc: d.polygon(pts,fill=fillc)
    d.line(pts,fill=c,width=2)
# 원피스(핑크 삼각형)
d.polygon([(32,36),(17,60),(47,59)],fill=(250,190,206,255)); wob([(32,36),(17,60),(47,59),(32,36)],(222,96,140,255))
for i in range(6): wob([(22+i*4,52),(23+i*4,58)],(240,140,170,255),1,1.2)  # 크레용 빗금
# 팔·지팡이
wob([(24,44),(12,40)],(90,60,50,255)); wob([(40,44),(52,36)],(90,60,50,255)); wob([(52,36),(56,20)],(200,150,60,255))
d.polygon([(56,14),(58,18),(62,18),(59,21),(60,25),(56,22),(52,25),(53,21),(50,18),(54,18)],fill=(255,220,90,255))
# 머리카락
blob(32,24,15,13,(110,70,50,255),(176,118,86,255))
# 얼굴(개구리 같은 연두빛, 넓적)
blob(32,27,11,8,(80,130,70,255),(196,228,160,255),j=1)
# 개구리 눈
for ex in (25,39):
    blob(ex,17,4,4,(60,110,60,255),(214,240,180,255),n=12,j=.5); d.point((ex,17),fill=(30,30,30,255)); d.point((ex+1,17),fill=(30,30,30,255))
# 크게 벌린 입
wob([(23,29),(27,32),(32,33),(37,32),(41,29)],(150,60,60,255))
# 볼
d.ellipse((22,26,25,28),fill=(250,150,170,255)); d.ellipse((39,26,42,28),fill=(250,150,170,255))
# 삐뚤어진 왕관
wob([(22,10),(25,3),(29,9),(33,1),(37,8),(41,2),(43,10),(22,10)],(220,160,40,255))
# 하트 낙서 + 서명줄
wob([(6,8),(8,6),(10,8),(8,11),(6,8)],(240,120,150,255),1)
wob([(44,62),(50,61),(56,62)],(90,140,110,255),1)
im.save('/home/claude/app6/img/prop/draw-r.png')
for f in ['teacup','easel','draw-r']:
    Image.open(O+f+'.png').resize((Image.open(O+f+'.png').width*6,Image.open(O+f+'.png').height*6),Image.NEAREST).save(f'/tmp/pv_{f}.png')
