from PySide6.QtWidgets import QApplication
from cartoons import *
from stage import text
from wardrobe import ITEMS
app=QApplication([])
im=QImage(1080,5160,QImage.Format_RGB32)
p=QPainter(im)
p.setRenderHint(QPainter.Antialiasing)
grad(p,0,0,1080,5160,'#161434','#30205f')
text(p,40,26,1000,74,'TỦ ĐỒ ĐẤU TRƯỜNG',54,'#ffde76')
text(p,40,100,1000,45,'!điểmdanh   +20 xu      •      !xu      •      !kho      •      !tháo',26,'#83f5dc')
for code,(name,price,slot) in ITEMS.items():
    x=35+340*((code-1)%3)
    y=166+245*((code-1)//3)
    box(p,x,y,327,232,26,'#363057','#61539e',2)
    box(p,x+15,y+15,57,43,13,'#604aad')
    text(p,x+15,y+12,57,46,f'{code:02}',27,'white')
    text(p,x+206,y+10,115,49,f'{price} xu',23,'#ffe387')
    p.save()
    p.translate(x+164,y+151)
    p.scale(1.02,1.02)
    if slot=='stand':
        from collection import draw
        p.translate(0,-60);draw(p,code)
    else:player(p,(code*3%48,code%2,7 if code%2 else 6,code%5),1.2,0,0,False,False,{slot:code})
    p.restore()
    box(p,x+10,y+151,307,72,19,'#242042')
    text(p,x+20,y+152,287,39,name,27,'white')
    text(p,x+20,y+191,287,29,f'!mua {code:02}',21,'#88eed7')
text(p,15,5080,1050,58,'Mua là đeo ngay   •   Đổi món đã có bằng !đeo và mã số',26,'#eee7ff')
p.end()
im.save('tu-do-60.png')
