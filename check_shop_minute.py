from stage import Stage,Qt
from game import Game
from PySide6.QtWidgets import QApplication
app=QApplication([])
stage=Stage()
g=Game(demo=False)
g.deck=[('Địa lý','Hướng ngược với hướng Bắc?',['Nam'])]
g.start()
def say(s,i='1'):g.submit(i,'@MinhAnh' if i=='1' else '@Bao',s,g.begin+1)
say('Nam')
with g.db:g.shop.credit('1',2500)
for i in [4,7,15,19,26,42,55]:say(f'mua {i}')
say('mặc 04')
assert g.shop.outfits['1']['hat']==4
say('mac 03')
assert g.shop.outfits['1']['hat']==4
say('kho đồ')
say('kho do','2')
g.number=20
g.reveal()
g.finish_season()
assert g.end-g.break_start==100
for j in range(10):
    now=g.break_start+30+j*6
    im=stage.render(g,now)
    if not j:
        assert g.shop.current=='1'
        im.scaledToWidth(720,Qt.SmoothTransformation).save('mua-sam.png')
        im.copy(0,1335,1080,140).save('kho-do.png')
        say('kho đồ 2')
    if j==1:assert g.shop.current=='2'
    if j==2:assert g.shop.current=='1' and g.shop.page==1
    if j==3:assert g.shop.current is None
stage.render(g,g.end-1)
g.close()
print('OK inventory, queue, ownership, 10 shop pages, timer')

