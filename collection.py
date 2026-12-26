"""Small painted sprites in character coordinates, shared by all seats."""
from functools import lru_cache
from cartoons import QImage,QPainter,INK,box,oval,path,line,star,pi,sin,cos

PAIRS=[('#fff0d8','#e7646b'),('#8860db','#422777'),('#ff89ce','#bd368e'),('#ffcc48','#f65b22'),('#a5f6ff','#178ee7'),('#a1f990','#0a9484')]
TRIM=['#ff6869','#55d7ff','#ffbf40','#53facd','#d792ff','#ffdf70']
def heart(p,x,y,r,c):
    p.save();p.translate(x,y);p.scale(r/10,r/10)
    path(p,c,[(0,9),(-22,-7,-5,-14,0,-5),(5,-14,22,-7,0,9)],'#8f194f',1.7)
    p.restore()

def trim(p,item):
    i=item-31
    c=TRIM[i]
    box(p,5,4,138,12,5,c,INK,2)
    for x in (12,136):line(p,x,26,x,88,c,5)
    for x in range(19,136,22):
        if i==0:heart(p,x,10,5,'white')
        elif i==1:path(p,INK,[(x-9,12),(x,1,x,16,x+9,7),(x,19,x,7,x-9,12)],None)
        elif i==2:oval(p,x,10,5,4,'#995219')
        elif i==3:path(p,INK,[(x-7,10),(x,5),(x+7,10),(x,15)],None)
        elif i==4:path(p,'white',[(x,4),(x-6,11),(x,11),(x-3,16),(x+6,8),(x,8)],None)
        else:star(p,x,10,6,INK)

def paint(p,item):
    group,i=divmod(item-13,6)
    a,b=PAIRS[i]
    if group==0:
        for d in (-1,1):
            p.save();p.scale(d,1)
            if i==0:
                for k in range(3):
                    p.save();p.translate(14,4+k*7);p.rotate(k*14)
                    path(p,'#fff9ed',[(0,6),(10,-19,36,-16,58,-37),(55,-2,26,12,0,6)],'#5772a2')
                    path(p,'#a9e6ff',[(3,5),(44,-9),(38,4,3,5)],None);p.restore()
            elif i==1:
                path(p,b,[(6,5),(34,-45),(72,-34),(49,-26,70,7),(49,-8,41,16),(28,7,12,27)])
                for x,y in [(67,2),(41,14),(12,20)]:line(p,35,-36,x,y,a,3)
                oval(p,35,-36,5,5,'#ffdd65',INK,2)
            elif i==2:
                path(p,a,[(10,0),(76,-87,88,-16,52,0),(87,29,38,43,10,0)])
                oval(p,51,-19,12,13,b);oval(p,49,13,9,7,'#8754bb');star(p,51,-20,7,'#fffacf')
            elif i==3:
                path(p,b,[(10,14),(14,-28,45,-13,53,-47),(65,-35,58,-15),(72,-24),(68,20,28,25,10,14)])
                path(p,a,[(19,10),(43,4,49,-18),(53,2),(61,-3),(51,27,19,10)],None)
            elif i==4:
                for k in range(3):
                    p.save();p.translate(8,7);p.rotate(28*k)
                    path(p,a,[(0,4),(24,-33),(58,-49),(41,-7),(18,9)])
                    path(p,b,[(2,4),(54,-45),(37,-8)],None);p.restore()
            else:
                path(p,a,[(9,8),(28,-42,56,-13,68,-41),(80,12,46,36,9,8)])
                path(p,None,[(15,11),(44,4,64,-28)],b,4)
                for j in range(3):line(p,32+j*9,5-7*j,34+j*9,-12-4*j,b,2)
            p.restore()
    elif group==1:
        face=['#403766','#ffb760','#fff1db','#ffd145','#ff945e','#b98661'][i]
        for d in (-1,1):
            if i in (0,5):path(p,face,[(d*3,-12),(d*14,-25),(d*17,-3)])
            if i==1:oval(p,16*d,-6,6,12,'#80432d',INK,2)
            if i==2:
                oval(p,8*d,-17,5,12,face,INK,2);oval(p,8*d,-18,2,7,'#ff9fbe')
            if i==3:oval(p,12*d,-13,9,8,'#a3edff',INK,2)
            if i==4:path(p,'#ffce50',[(12*d,-4),(24*d,-10),(23*d,9),(12*d,4)])
        oval(p,0,0,17,16,face,INK,2.5)
        if i==3:line(p,-10,9,10,9,INK,4)
        if i==4:oval(p,0,8,12,6,'#fff2b3')
        for d in (-1,1):
            if i in (0,5):oval(p,7*d,-3,6,7,'#fff3bf')
            oval(p,7*d,-3,2.8,3.8,INK);oval(p,7*d-1,-4,1,1,'white')
            oval(p,10*d,4,3,1.6,'#ff7189')
        path(p,'#ffbd47' if i==5 else '#f5637a',[(-3,2),(3,2),(0,6)],INK,1.5)
    elif group==2:
        if i==0:
            for j in range(12):p.rotate(30);path(p,'#ffc14d',[(-5,-49),(0,-63),(5,-49)],'#bd691e',1.5)
            oval(p,0,0,49,49,None,'#ffdc61',5)
        elif i==1:
            path(p,'#ffe988',[(-14,-56),(-95,-20,-38,80,38,37),(-30,43,-53,-18,-14,-56)],'#ac65ea')
            star(p,33,-40,14,'#f6d2ff')
        elif i==2:
            for j,c in enumerate(['#ff6874','#ffae3b','#fff770','#5af092','#60ccff','#bd94ff']):
                r=64-4*j
                path(p,None,[(-r,0),(-r,-r*1.35,r,-r*1.35,r,0)],c,5)
        elif i==3:
            for j in range(3):path(p,None,[(-66,-4+j*7),(-40,-65+j*6,42,-40+j*5)],['#ff6740','#ffc158','#fff198'][j],4)
            star(p,43,-37,16,'#ffda50')
        elif i==4:
            for j in range(12):
                p.rotate(30);path(p,'#8bffdf' if j%2 else '#9ab3ff',[(-9,-41),(0,-64),(8,-44)],None)
        else:
            p.rotate(-22);oval(p,0,0,72,34,None,'#90efff',4)
            oval(p,-66,-12,10,10,'#ffcb4f',INK,2);oval(p,66,13,7,7,'#c68fff',INK,2)
    elif group==3:
        box(p,-55,-33,110,66,13,'#272052',TRIM[i],5)
        p.save();p.translate(-55,-33);p.scale(.74,.65);trim(p,item);p.restore()
    elif group==4:
        if i==0:
            for d in (-1,1):
                oval(p,21*d,-17,13,14,'#6bd95f',INK)
                oval(p,21*d,-17,8,9,'white');oval(p,21*d,-16,4,6,INK)
            box(p,-37,-11,74,21,10,'#92e762',INK)
            path(p,None,[(-8,-4),(0,6,8,-4)],INK,3)
        elif i==1:
            line(p,0,-16,5,-33,'#51bc6c',7)
            for j in (-1,1,0):oval(p,j*19,-6,18,21,'#ff932b','#78331a')
            for d in (-1,1):path(p,INK,[(d*7,-5),(d*20,-14),(d*21,-4)],None)
        elif i==2:
            path(p,'#f8fbff',[(-33,8),(-45,-27,0,-17),(42,-27,33,8)])
            box(p,-37,0,74,10,4,'#377edf',INK)
            star(p,0,-7,9,'#f7b125')
        elif i==3:
            path(p,'#ff649b',[(-24,3),(6,-40),(23,3)])
            for j in range(3):line(p,-16+j*6,-4-j*10,17-j*4,-10-j*10,'#fff392',5)
            oval(p,6,-40,8,8,'#75ffff',INK,2)
        elif i==4:
            box(p,-37,-24,74,35,14,'#9d5632',INK)
            for d in (-1,1):
                oval(p,17*d,-6,15,13,'#60c7ed','#ffe77c',4);line(p,17*d-5,-5,17*d,-11,'white',3)
        else:
            for d in (-1,1):
                path(p,'#f8843e',[(d*10,3),(d*31,-33),(d*39,6)])
                path(p,'#ffdbb8',[(d*21,-5),(d*30,-21),(d*34,2)],None)
            path(p,'#ff9d48',[(-38,3),(0,-35,38,3),(0,15)])
            oval(p,0,10,6,5,INK)
    elif group==5:
        line(p,-36,-3,36,-3,INK,5)
        for d in (-1,1):
            p.save();p.scale(d,1);p.translate(16,0)
            if i==0:
                pts=[(sin(j*pi/5)*(18 if j%2==0 else 9),-cos(j*pi/5)*(18 if j%2==0 else 9)) for j in range(10)]
                path(p,'#ffcc4a',pts,INK,2)
            elif i==1:path(p,'#b43374',[(-14,-8),(21,-15),(12,10),(-13,17,-14,-8)],'#ff94c3',3)
            elif i==2:oval(p,0,0,13,13,'#885be1',INK,3)
            elif i==3:
                box(p,-15,-9,31,19,1,INK)
                for j in range(3):box(p,j*6-7,-6+j*4,5,5,0,'white')
            elif i==4:box(p,-16,-12,33,25,10,'#3c7abd','#59f5f5',4)
            else:
                oval(p,0,2,12,10,INK);line(p,10,2,10,-19,INK,4);line(p,10,-19,16,-15,INK,4)
            if i!=3:line(p,-6,-1,-1,-5,'#fffafe',3)
            p.restore()
    elif group==6:
        if i==0:
            for j in (-2,2,-1,1,0):
                p.save();p.rotate(j*38);oval(p,0,-9,7,13,'#ff9fc9','#aa2756',2);p.restore()
        elif i==1:
            for d in (-1,1):path(p,'#6f41af',[(0,0),(31*d,-19),(24*d,9),(14*d,3),(8*d,14)])
        elif i==2:path(p,'#3bbbf6',[(-6,-10),(7,-10),(12,13),(0,23),(-12,13)])
        elif i==3:
            path(p,'#f32d55',[(-32,-13),(0,-7),(32,-13),(0,12)])
            path(p,'#cb2050',[(0,0),(16,2),(27,20),(7,13)])
        elif i==4:box(p,-29,-8,58,13,6,'#ef454c',INK,2)
        else:
            for d in (-1,1):path(p,'#36edb4',[(0,0),(22*d,-15),(32*d,0),(22*d,14)])
        oval(p,0,1,12 if i==4 else 8,11 if i==4 else 8,'#ffcd38',INK,2)
        if i==4:line(p,-10,0,10,0,INK,2);oval(p,0,6,2,3,INK)
    else:
        if i==0:heart(p,0,0,10,'#ff5373')
        elif i==1:
            oval(p,0,0,10,10,'#7749e4ff','#a4f6ff',2);star(p,-3,-4,5,'white')
        elif i==2:
            for j in range(3):p.rotate(60);line(p,0,-11,0,11,'#e2fbff',3)
        elif i==3:path(p,'#f7d6ff',[(3,-14),(-10,2),(-1,2),(-5,13),(10,-3),(3,-3)],'#9f52ff',2)
        elif i==4:
            for j in range(5):p.rotate(72);oval(p,0,-6,4,5,'#ff9cc4')
            oval(p,0,0,4,4,'#ffef56')
        else:
            oval(p,0,0,13,13,'#54fbff61');star(p,0,0,9,'#fff96d');oval(p,0,0,3,3,'white')

@lru_cache(64)
def sprite(item):
    im=QImage(160,144,QImage.Format_ARGB32_Premultiplied)
    im.fill(0)
    p=QPainter(im);p.setRenderHint(QPainter.Antialiasing)
    p.translate(80,72)
    try:paint(p,item)
    finally:p.end()
    import numpy as np
    alpha=np.frombuffer(im.constBits(),dtype=np.uint32).reshape(144,160)
    y,x=np.nonzero(alpha)
    left,top=int(x.min()),int(y.min())
    return left-80,top-72,im.copy(left,top,int(x.max())-left+1,int(y.max())-top+1)

def draw(p,item):
    p.drawImage(*sprite(item))

def behind(p,gear,t):
    if 'aura' in gear:
        p.save();p.translate(0,-62+3*sin(2*t));draw(p,gear['aura']);p.restore()
    if 'wings' in gear:
        p.save();p.translate(0,-35);p.scale(.92+.09*sin(5*t),.85+.15*sin(5*t));draw(p,gear['wings']);p.restore()

def front(p,gear,t):
    if 'pet' in gear:
        p.save();p.translate(55+3*sin(2*t),-25+6*cos(t*3));p.rotate(6*sin(t*3));draw(p,gear['pet']);p.restore()
    if 'fx' in gear:
        for j in range(4):
            u=(t*.53+j*.25)%1
            p.save();p.translate((-1 if j%2 else 1)*(54+10*sin(6*u+j)),-12-103*u)
            p.setOpacity(min(1,5*u,5*(1-u)))
            k=.54+.32*sin(pi*u)
            p.scale(k,k);draw(p,gear['fx']);p.restore()
