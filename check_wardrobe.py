from pathlib import Path
from tempfile import TemporaryDirectory
from game import Game,SCHOOL
from stage import Stage,Qt
from PySide6.QtWidgets import QApplication
from unittest.mock import patch
import time
app=QApplication([])
stage=Stage()
with TemporaryDirectory() as tmp:
    db=Path(tmp)/'test.sqlite'
    g=Game(db,False)
    g.select_bank(SCHOOL)
    def say(i,msg):
        return g.submit(str(i),'@Bạn'+str(i),msg,time.time())
    g.start()
    for i in range(25):
        say(i,'!điểmdanh')
        assert g.shop.balance(str(i))==20
        say(i,'!mua 01')
        say(i,'!mua 1')
        assert g.shop.balance(str(i))==0
        say(i,'!mua 12')
        assert g.shop.owned(str(i))==[1]
        with g.db:g.shop.credit(str(i),1000)
        say(i,'!mua '+str(i%12+1))
        assert str(i) not in g.attempts
    assert len(g.shop.queue)==4
    for i in (1,4,8,10,11):
        say(i,'!tháo')
        say(i,'!đeo '+str(i%12+1))
    say(0,'!mua 7');say(0,'!mua 9')
    assert len(g.shop.outfits['0'])==3
    g.shop.bubbles.clear()
    g.shop.queue.clear()
    say(2,'!xu')
    t=time.time()
    def save(name,now):
        stage.render(g,now).scaledToWidth(720,Qt.SmoothTransformation).save(name+'.png')
    save('wardrobe-test',t+2)
    with patch('stage.player', wraps=__import__('cartoons').player) as draw:
        scales=[]
        def capture(p,*args):
            scales.append((p.transform().m11(),p.transform().m22()))
            __import__('cartoons').player(p,*args)
        draw.side_effect=capture
        for delay in (.1,2,4.9,5.1):stage.render(g,t+delay)
        assert len(scales)==84 and len(set(scales))==1
    for r in range(20):
        if r:g.start()
        for i in range(3):
            g.submit(str(i),'@Bạn'+str(i),g.question[2][0],g.begin+i+1)
        g.reveal()
        g.shop.settle(g)
    g.finish_season()
    assert g.shop.balance('0')==1000-70-100+100+60+30+100
    assert -1 in g.shop.owned('0')
    say(0,'!cúp 1')
    assert g.shop.outfits['0']['hat']==-1
    for i in (0,1,2,3,4,5):save('shop-test'+str(i),g.break_start+10*i+5)
    save('chest-test',g.break_start+8)
    g.close()
    g=Game(db,False)
    assert g.shop.outfits['0']['hat']==-1
    old=g.shop.balance('0')
    say(0,'!diemdanh')
    assert old==g.shop.balance('0')
    say(0,'!tháo')
    assert not g.shop.outfits.get('0')
    say(0,'!kho')
    assert '0' in g.shop.requests
    from wardrobe import ITEMS
    with g.db:g.shop.credit('0',20000)
    for code,(_,price,layer) in ITEMS.items():
        say(0,f'!shop {code}')
        say(0,f'!mua {code}')
        assert g.shop.outfits['0'][layer]==code
    assert len(g.shop.outfits['0'])==8
    say(0,'!tháo 60')
    assert len(g.shop.outfits['0'])==7
    g.close()
    g=Game(db,False)
    assert len(g.shop.outfits['0'])==7
    g.close()
print('Wardrobe OK')
