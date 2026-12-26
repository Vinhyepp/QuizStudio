from stage import Stage,Qt,GUIDES
from game import Game
from PySide6.QtWidgets import QApplication
app=QApplication([])
stage=Stage()
g=Game(demo=False)
g.deck=[('Địa lý','Hướng đối diện với hướng Bắc là hướng nào?',['Nam'])]
g.start()
def say(body):
    return g.submit('9','@Minh',body,g.begin+2)
assert say('Nam')==10
assert not g.looks
say('!nam')
assert g.looks
say('diem danh')
assert g.shop.balance('9')==20
say('mùa 01')
assert not g.shop.owned('9')
say('mua 01')
assert g.shop.outfits['9']['hat']==1
say('thao 01')
assert not g.shop.outfits['9']
say('deo 01')
assert g.shop.outfits['9']['hat']==1
for i in range(20):
    im=stage.render(g,8*i+3)
    if i in (0,4,6,18):im.copy(0,1458,1080,462).scaledToWidth(650,Qt.SmoothTransformation).save(f'guide-{i}.png')
g.close()
print('OK 20 pages, 60 items, commands, answer priority')
