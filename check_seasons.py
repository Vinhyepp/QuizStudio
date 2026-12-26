from studio import *
from unittest.mock import patch
from tempfile import TemporaryDirectory
from game import close_guess
from banter import reaction
app=QApplication([])
w=Studio()
w.voice.setChecked(False)
w.g.close()
assert close_guess('butchi',['butchii']) and close_guess('danhng',['danang'])
assert not close_guess('19',['18'])
with TemporaryDirectory() as d:
    w.g=g=Game(d+'/g.db',False)
    g.select_bank('cauhoi-tiep.txt')
    def save(file,t):
        w.stage.render(g,t).scaledToWidth(540,Qt.SmoothTransformation).save(file+'.png')
    with patch('time.time',return_value=1000) as clock:
        for i in range(100):
            if i==0:w.advance()
            if g.phase=='summary':
                clock.return_value=g.end+.1
                w.tick()
            if g.phase=='countdown':
                clock.return_value=g.end
                w.tick()
            assert g.number==i%20+1 and g.season==1+i//20
            if i%20==0:assert not g.season_scores
            ans=g.question[2][0]
            names=['@MinhAnh','@Hải_Đăng','@NgọcMai','@BảoLong','@MâyTrắng']
            for j in range(5):
                k=(j+i//20)%5
                g.submit(str(k),names[k],ans,g.begin+1+j)
            if i==0:
                prev={}
                assert len({reaction(g,'first',prev) for _ in range(20)})==20
            if i==82:save('season-question',g.begin+2)
            clock.return_value=g.end
            w.tick()
            assert g.phase=='result'
            clock.return_value=g.end+.1
            w.tick()
            if g.number==20 and g.phase=='summary':
                assert g.champion==(g.season,names[i//20],210)
                if i==99:save('season-hall',clock.return_value+1)
            else:
                assert i%20!=19
                assert g.phase=='countdown' and g.number==i%20+1
        assert len(g.champions)==5
        w.advance()
        clock.return_value=g.end
        w.tick()
        assert g.season==6 and g.number==1
    g.close()
    g=Game(d+'/g.db',False)
    assert g.season==6 and len(g.champions)==5 and not g.season_scores
    g.close()
w.g=g=Game(':memory:',False)
g.select_bank('cauhoi-tiep.txt')
for i in range(380):
    g.start(now=20)
    g.reveal()
    if g.number==20:
        g.finish_season()
        assert not g.champion
assert g.season==19 and g.number==20
g.start()
assert g.season==20 and g.number==1
g.deck=[('Đố vui','Từ nào?',['Bút chì'])]
g.start(now=100)
assert g.submit('a','An','butch',101)==0 and 'a' in g.near
assert g.submit('a','An','butchi',102)==10 and not g.near
w.close()
print('Seasons OK')
