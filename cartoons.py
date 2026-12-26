"""Original layered cartoon artwork, in local character coordinates."""
from math import sin, cos, pi
from functools import lru_cache
from PySide6.QtCore import Qt,QRectF,QPointF
from PySide6.QtGui import QColor,QPen,QImage,QPainter,QPolygonF,QPainterPath,QLinearGradient
INK='#151431'
@lru_cache(256)
def col(s): return QColor(s)
@lru_cache(256)
def pen(s,w):
    return QPen(col(s),w,Qt.SolidLine,Qt.RoundCap,Qt.RoundJoin)
def brush(p,c,stroke,w):
    p.setBrush(col(c) if c else Qt.NoBrush)
    p.setPen(pen(stroke,w) if stroke else Qt.NoPen)
def oval(p,x,y,a,b,c,s=None,w=3):
    brush(p,c,s,w); p.drawEllipse(QRectF(x-a,y-b,2*a,2*b))
def box(p,x,y,a,b,r,c,s=None,w=3):
    brush(p,c,s,w); p.drawRoundedRect(QRectF(x,y,a,b),r,r)
def path(p,c,points,s=INK,w=3):
    q=QPainterPath(QPointF(*points[0]))
    for pt in points[1:]:
        if len(pt)==2: q.lineTo(*pt)
        elif len(pt)==4: q.quadTo(*pt)
        else: q.cubicTo(*pt)
    if c: q.closeSubpath()
    brush(p,c,s,w); p.drawPath(q)
def line(p,x,y,u,v,c,w):
    p.setPen(pen(c,w));p.drawLine(QPointF(x,y),QPointF(u,v))
def star(p,x,y,r,c):
    path(p,c,[(x,y-r),(x+r*.27,y-r*.25),(x+r,y),(x+r*.27,y+r*.25),(x,y+r),(x-r*.27,y+r*.25),(x-r,y),(x-r*.27,y-r*.25)],None)
def grad(p,x,y,w,h,a,b):
    g=QLinearGradient(0,y,0,y+h);g.setColorAt(0,col(a));g.setColorAt(1,col(b))
    p.fillRect(QRectF(x,y,w,h),g)

SKIN=['#ffcca1','#ed9c6e','#ffdfbc','#c37b54','#ffbc8e','#ffdbb1']
HAIR=['#302443','#824434','#24233d','#593363','#492432','#28416a','#b74935','#563226','#3b2a60']
SHIRT=['#fb5168','#19ceba','#ffa728','#7665ff','#ff69ac','#3594ff','#99dc47','#fb7644']
def parts(actor):
    return actor if isinstance(actor,tuple) else (actor,-1,-1,-1)

def palette(actor):
    i,_,_,c=parts(actor)
    skin=SKIN[(i*7+i//4)%6] if c<0 else ('#ffe1c5','#ffcfaa','#edb082','#ce895b','#a96747','#79442f')[c]
    return skin,HAIR[i%9],SHIRT[(i*3+i//5)%8]

@lru_cache(144)
def head(i,expression,glasses=False,hat=False):
    im=QImage(140,130,QImage.Format_ARGB32_Premultiplied);im.fill(0)
    p=QPainter(im);p.setRenderHint(QPainter.Antialiasing);p.translate(70,76)
    skin,hair,shirt=palette(i)
    i,gender,style,_=parts(i)
    if style<0:style=(i%8,7,6)[gender+1]
    if hat and style in (2,4):style=7
    feminine=gender==1 or (gender<0 and style in (1,4,6))
    if style in (1,4,6):
        box(p,-43,-33,86,80,26,hair,INK)
    if style==1:
        for d in [-1,1]:
            oval(p,d*42,-13,14,23,hair,INK);oval(p,d*35,-22,7,8,shirt,INK,2)
    if style==4:
        oval(p,0,-43,20,16,hair,INK)
        box(p,-16,-37,32,10,5,shirt,INK)
    for d in (-1,1):
        oval(p,d*33,6,9,11,skin,INK)
        oval(p,d*35,7,3,5,'#d87861')
    box(p,-35,-32,70,71,29,skin,INK,3.5)
    path(p,'#24a03e32',[(-32,-9),(-12,-8,0,-19),(20,-5,33,-2),(30,-30),(-30,-30)],None)
    if style==0:
        path(p,hair,[(-34,0),(-43,-21),(-39,-33),(-43,-41),(-22,-40),(-10,-54),(-7,-45),(16,-54),(15,-45),(42,-42),(36,-29),(35,-1),(24,-23),(16,-15),(9,-24),(-8,-13),(-6,-21),(-27,-13)])
    elif style in (1,4):
        path(p,hair,[(-36,-1),(-49,-43,-5,-45),(25,-49,39,-24),(36,1),(22,-20),(20,-12),(7,-12),(3,-24),(1,-12),(-24,-12),(-26,-20)])
    elif style==2:
        path(p,hair,[(-34,0),(-56,-47,14,-52,34,-27),(41,-22,34,1),(24,-18),(-2,-11,-25,-16)])
        path(p,shirt,[(-40,-19),(-41,-62,34,-50,36,-23),(13,-29,-40,-19)])
        path(p,'#fff2bf',[(-37,-18),(-15,-35,28,-30,50,-19),(54,-11,26,-14),(-37,-18)])
        star(p,-6,-36,8,'#fff')
    elif style==3:
        for x,y,r in [(-32,-15,10),(-30,-29,13),(-15,-39,14),(1,-36,16),(19,-36,13),(31,-25,12),(34,-13,9)]:
            oval(p,x,y,r,r,hair,INK,2)
        oval(p,0,-30,31,11,hair)
    elif style in (6,7):
        path(p,hair,[(-35,1),(-48,-24,-28,-43,-5,-44),(34,-51,46,-19,35,3),(24,-12,9,-27),(-4,-11,-24,-9),(-18,-17),(-30,-13)])
        if style==6:
            line(p,24,-26,33,-18,'#ffe886',5);line(p,20,-22,28,-14,'#fff',3)
    else:
        path(p,hair,[(-35,1),(-40,-9,-48,-38,-22,-35),(-5,-56,27,-37,35,-51),(53,-28,36,-13,24,-14),(29,-21),(3,-10,-23,-19)])
    if style!=2: path(p,None,[(-22,-30),(-15,-36,-5,-35)],'#50ffffff',4)
    for d in (-1,1):
        x=15*d
        oval(p,23*d,15,7,3.7,'#ed806d')
        if expression==4:
            path(p,None,[(x-7,5),(x,12,x+7,5)],INK,3.5)
        elif expression==1 or expression==2:
            path(p,None,[(x-6,8),(x,0,x+6,8)],INK,3.6)
        else:
            oval(p,x,6,5,7,INK); oval(p,x-1.4,3.8,1.8,2,'white')
        if i%5==3 and not glasses:
            oval(p,x,6,13,12,'#12ffffff',INK,2.8)
            line(p,-2,5,2,5,INK,2.4)
        if feminine:
            line(p,x+3*d,3,x+7*d,0,INK,2.2)
        if gender==1 and d==1:
            oval(p,34,15,4,5,'#ffe578',INK,1.5)
        if gender==0:
            line(p,x-5,-5,x+5,-6,INK,3)
        if style==5:
            box(p,40*d-7,-7,14,24,6,shirt,INK)
            box(p,40*d-3,-2,6,13,3,'#ffefad')
    if expression==2:
        path(p,'#6a2442',[(-11,17),(0,20,11,17),(9,36,-9,36,-11,17)],INK,2.5)
        oval(p,0,26,6,3,'#ff899a')
    elif expression==4: oval(p,0,22,4,4,'#843d51',INK,2)
    elif expression==3: oval(p,0,22,5,6,'#83263e',INK,2)
    else: path(p,None,[(-7,19),(0,26,7,19)],INK,2.7)
    p.end()
    return im

def body(p,skin,shirt,left,right,hit):
    box(p,-30,-38,60,56,22,shirt,INK,4)
    path(p,'#fff7e6',[(-15,-34),(0,-12),(15,-34)],INK,2)
    box(p,-9,-43,18,20,8,skin,INK,2)
    line(p,-20,-14,-20,0,'#42ffffff',4)
    for d in (-1,1):
        lift=left if d==-1 else right
        x=d*(43+lift*10)
        y=-8-lift*62
        if d==1 and hit: x-=hit*32; y+=hit*3
        elbow=(d*(40+lift*4),-7-24*lift)
        for color,w in [(INK,20),(shirt,14)]:
            line(p,d*20,-25,*elbow,color,w)
            line(p,*elbow,x,y,color,w)
        oval(p,x,y,10,10,skin,INK,3)
        if lift>.55:
            line(p,x-4,y-5,x-5,y-11,skin,4)

@lru_cache(900)
def pose(skin,shirt,left,right):
    im=QImage(136,128,QImage.Format_ARGB32_Premultiplied)
    im.fill(0)
    painter=QPainter(im)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.translate(68,96)
    body(painter,skin,shirt,left/32,right/32,0)
    painter.end()
    return im

def player(p,i,t,hit,win,champ,sleep=False,gear=None):
    from accessories import accessory
    gear=gear or {}
    skin,hair,shirt=palette(i)
    phase=2.41*parts(i)[0]
    joy=0<win<3.1
    blend=min(1,win/.3,(3.1-win)/.5) if joy else 0
    blend=blend*blend*(3-2*blend)
    cheer=(.5-.5*cos(win*8.4))*blend
    wave=(max(0,sin(t*1.36+phase)-.77)/.23)*(1-blend)
    if sleep: wave=0
    lift=.68*blend+.28*cheer
    nod=sin(t*2.6+phase)*2+hit*8-cheer*10
    p.save()
    if sleep: nod=7+3*sin(t*1.8+phase)
    p.translate(0,nod)
    from collection import behind,front
    behind(p,gear,t)
    if hit>.001:
        body(p,skin,shirt,lift,wave+lift,hit)
    else:
        p.drawImage(-68,-96,pose(skin,shirt,round(lift*32),round((wave+lift)*32)))
    p.translate(sin(t*1.7+phase)*2,-64)
    p.rotate(4*sin(t*1.9+phase)+cheer*6-hit*8)
    if sleep: p.rotate(-13+4*sin(t*1.8+phase))
    blink=(t+phase)% (2.4+parts(i)[0]%6*.38)<.14
    expr=2 if joy else (3 if hit>.3 else int(blink))
    p.drawImage(-70,-76,head(i,4 if sleep else expr,bool(gear.get('eyes')),bool(gear.get('hat'))))
    if gear.get('hat'):
        p.save();p.translate(0,-36)
        if gear['hat']==8:p.scale(.93,.82)
        accessory(p,gear['hat'],t)
        p.restore()
    if gear.get('eyes'):
        p.save();p.translate(0,6);accessory(p,gear['eyes'],t);p.restore()
    if gear.get('bow'):
        p.save();p.translate(0,42);p.scale(.92,.8);accessory(p,gear['bow'],t);p.restore()
    if champ and not gear.get('hat'):
        p.translate(0,-52+2*sin(t*3))
        path(p,'#ffcd38',[(-21,-17),(-10,-9),(0,-23),(10,-9),(21,-17),(16,0),(-16,0)],INK,3)
        box(p,-17,-5,34,7,3,'#ffe98b',INK,2)
        for x,y in [(-21,-17),(0,-23),(21,-17)]: oval(p,x,y,3,3,'#fff498',INK,1)
        star(p,0,-11,5,'#ff7056')
    p.restore()
    front(p,gear,t)
    if hit>.05:
        p.save()
        p.translate(0,nod)
        line(p,30,-14,41-39*hit,-9,INK,17)
        line(p,30,-14,41-39*hit,-9,shirt,11)
        oval(p,41-39*hit,-9,10,10,skin,INK,3)
        p.restore()

def puzzle(p,t):
    p.save(); p.translate(303,240+7*sin(3*t));p.rotate(4*sin(2*t))
    p.save();p.translate(-42,0);p.rotate(12*sin(7*t))
    path(p,'#ff8053',[(0,0),(-48,-34),(-37,0),(-48,34)],INK,5)
    p.restore()
    path(p,'#ffc335',[(-33,-24),(-28,-65,21,-53),(33,-19)],INK,5)
    oval(p,0,0,62,42,'#ff8a35',INK,5)
    path(p,'#ffe7a0',[(-54,10),(-23,26,50,9),(35,50,-37,49,-54,10)],None)
    path(p,'#ff5b41',[(-8,3),(-30,-6,-28,17),(-5,22,-8,3)],INK,3)
    oval(p,31,-8,14,16,'white',INK,3);oval(p,35,-7,7,9,INK);oval(p,37,-11,2,2,'white')
    path(p,None,[(40,14),(47,20,54,12)],INK,3)
    for j in range(3):
        a=(t*.85+j/3)%1
        oval(p,72+sin(a*9)*5,8-60*a,3+4*a,3+4*a,None,'#6bc9dd',2)
    p.restore()
    p.save();p.translate(589,239+5*cos(3*t));p.rotate(5*cos(3*t))
    path(p,'#653643',[(-15,-41),(42,-67,57,-9),(68,8),(56,9),(65,42),(17,46)])
    path(p,'#bf6943',[(-66,9),(-30,-31),(-35,-64),(-10,-44),(14,-65),(16,-35),(41,-22,44,50),(0,50),(-8,15),(-41,38),(-68,42,-66,9)],INK,5)
    path(p,'#fff1cb',[(-68,9),(-53,-7,-37,10),(-21,32,-48,39),(-70,39,-68,9)],INK,3)
    oval(p,-51,15,4,6,INK);oval(p,-14,-10,6,8,INK);oval(p,-15,-13,2,2,'white')
    path(p,'#713945',[(-27,-38),(-1,-51,18,-37),(5,-23,-35,-22)],INK,3)
    p.restore()
