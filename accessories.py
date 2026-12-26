from cartoons import INK,box,line,oval,path,star,pi,sin,cos,Qt,QRectF,col
from PySide6.QtGui import QFont
from wardrobe import ITEMS

def accessory(p,item,t):
    p.save()
    if item>=13:
        from collection import draw
        if 25<=item<=30:p.scale(.55,.55)
        draw(p,item);p.restore();return
    wave=sin(4*t)
    if item in (2,5,9):
        a,b,c={2:('#ff4878','#bc215b','#ffb8c8'),5:('#28cbe6','#207bbf','#b1ffff'),9:('#b957fa','#6a32c1','#ffef81')}[item]
        p.rotate(5*wave)
        for d in (-1,1):
            p.save();p.scale(d,1)
            path(p,b,[(2,1),(14,2),(23,22),(14,18),(8,23)])
            path(p,a,[(2,-3),(30,-27,30,-11),(37,28,4,6)],INK,3)
            line(p,10,0,20,-5,b,3)
            oval(p,24,-9,3,2,c)
            p.restore()
        oval(p,0,1,9,9,c,INK)
        if item==9:star(p,0,0,11,'#fff671')
    elif item in (3,7,11):
        line(p,-36,-3,36,-3,INK,5)
        for d in (-1,1):
            p.save();p.translate(16*d,0)
            if item==7:
                path(p,'#f33171',[(0,13),(-32,-8,-9,-20,0,-9),(9,-20,32,-8,0,13)],'#781948',3)
                oval(p,-7,-6,4,2,'#ffdeec')
            else:
                box(p,-15,-11,30,23,7,'#262249' if item==3 else '#289cca',INK,3)
                path(p,'#6cddef' if item==11 else '#635bb7',[(-13,7),(13,-6),(10,8),(-7,10)],None)
                line(p,-10,0,-4,-6,'white',3)
            p.restore()
        star(p,24,-9,5+3*wave,'white')
    elif item==1:
        path(p,'#ff4c5d',[(-39,6),(-38,-39,34,-37,36,6)],INK,4)
        path(p,'#f62656',[(-38,4),(-16,-7,42,-1,48,8),(47,18,-16,4,-38,12)])
        for d in (-1,1):path(p,'#77dc80',[(0,-18),(d*25,-13),(d*12,-27),(0,-26)],INK,2)
        for x in (-18,-4,11,23):oval(p,x,-9+abs(x)*.13,1.8,3,'#fff6a6')
    elif item in (4,6,8,12):
        for d in (-1,1):
            p.save();p.translate(d*28,0);p.scale(d,1);p.rotate(6*wave)
            if item==4:
                path(p,'#50446d',[(-20,-3),(7,-36,14,-32),(21,-18,13,12)],INK,4)
                path(p,'#ff92b9',[(-8,-4),(9,-23),(11,4)],None)
            if item==6:
                oval(p,0,-11,16,16,'#be6e42',INK,4)
                oval(p,0,-11,9,9,'#ffdba8')
            if item==8:
                p.rotate(12+7*wave)
                oval(p,0,-14,12,29,'#fff3ed',INK,4)
                oval(p,0,-17,6,20,'#ff9cba')
            if item==12:
                path(p,'#ffbf3a',[(-10,3),(4,-12,0,-31),(8,-28,11,-20),(18,-27),(16,-9,8,5)])
                line(p,1,-8,10,-11,'#ed7140',3)
            p.restore()
        if item in (6,12):
            box(p,-39,-18,78,33,15,'#e79251' if item==6 else '#27c5a1',INK,4)
            for d in (-1,1):oval(p,17*d,-4,3.4,5,INK)
            if item==6:
                oval(p,0,2,11,9,'#fff0cf')
                oval(p,0,0,5,3,INK)
            else:
                for d in (-1,1):path(p,'#ffffef',[(d*18,12),(d*14,21),(d*10,12)])
                star(p,0,-8,8,'#fff987')
        else:path(p,None,[(-35,5),(-4,-16,35,5)],'#ff8caa',5)
    elif item==10:
        path(p,'#7342cd',[(-32,5),(-5,-51,8,-43),(32,-34),(10,-28),(28,5)],INK,4)
        box(p,-27,-7,53,13,5,'#fb9f47',INK)
        oval(p,0,6,45,9,'#502d9a',INK,4)
        star(p,26,-31,9+2*wave,'#ffe960');star(p,-3,-14,7,'#fff9ae')
    elif item<0:
        path(p,'#ffca3a',[(-34,-22),(-16,-12),(0,-34),(16,-12),(34,-22),(27,9),(-27,9)],INK,4)
        box(p,-30,0,60,10,4,'#fff27d',INK)
        box(p,-17,-19,34,25,8,'#7c33a9',INK,2)
        f=QFont('Segoe UI');f.setBold(True);f.setPixelSize(16 if item>-100 else 12)
        p.setFont(f);p.setPen(col('white'));p.drawText(QRectF(-17,-20,34,26),Qt.AlignCenter,str(-item))
        star(p,0,-30,7+3*wave,'white')
    if item>=9:
        for d in (-1,1):star(p,d*40,-13+wave*d*7,5+2*wave,'#ffdc49')
    p.restore()

def shop(p,page,t,text,left):
    box(p,44,168,992,400,24,'#201945')
    text(p,70,172,940,53,f'MUA SẮM    •    {left} GIÂY    |    Trang {page+1}/{len(ITEMS)//6}',31,'#ffe580')
    for i in range(6):
        code=page*6+i+1
        label,price,_=ITEMS[code]
        x=64+320*(i%3);y=230+153*(i//3)
        box(p,x,y,310,143,19,'#40346b', '#645889',2)
        box(p,x+12,y+12,54,33,10,'#7664bb')
        text(p,x+12,y+10,54,36,f'{code:02}',23,'white')
        p.save();p.translate(x+155,y+52+3*sin(t*3+i));p.scale(1.1,1.1)
        accessory(p,code,t+i)
        p.restore()
        text(p,x+5,y+95,300,42,f'{label}  ·  {price} xu',26,'#fff3b7')
    text(p,90,524,900,43,f'mua {page*6+1:02}  để mua và mặc    •    kho đồ  để xem    •    mặc {page*6+1:02}  để đổi',24,'#75efdd')

def bubble(p,x,y,msg,t,text,age):
    enter=1-(1-min(1,age/.24))**3
    fade=min(1,max(0,(5-age)/.55))
    p.save()
    p.setOpacity(enter*fade)
    p.translate(x,y-150+10*(1-enter)-6*(1-fade)+1.5*sin(3*t))
    box(p,-70,0,140,41,17,'#fff8ce',INK,3)
    path(p,'#fff8ce',[(-8,38),(0,46),(8,38)],None)
    if msg.endswith(' xu'):
        width=2+10*abs(cos(5*t))
        oval(p,-50,20,width,13,'#ffbc22','#a75b17',2)
        star(p,-50-width*.27,17,width*.5,'#ffffbb')
        text(p,-36,0,103,41,msg,25 if len(msg)<=6 else 22 if len(msg)<=8 else 18,INK)
    else:text(p,-68,0,136,41,msg,22,INK)
    p.restore()

