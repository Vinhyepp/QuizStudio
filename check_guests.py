from studio import *
from guests import Guests
from unittest.mock import patch
from tempfile import TemporaryDirectory
app=QApplication([])
s=Stage()
with TemporaryDirectory() as d:
    g=Game(':memory:',False)
    g.guests=Guests(d+'/daily.sqlite')
    for i in range(25):g.guests.remember(str(i),'@p'+str(i),True)
    for i in range(3):g.guests.remember('24','@p24',True)
    g.guests.close()
    g.guests=Guests(d+'/daily.sqlite')
    assert len(g.guests.rows)==21 and g.guests.rows[0][1]=='@p24'
    assert not g.active and not g.rank()
    s.render(g,100)
    with patch('time.time',return_value=101):
        g.submit('web:@p24','@P24','hi',101)
        assert len(g.guests.missing(21))==20 and 'web:@p24' in g.woke
        assert g.seats==['web:@p24'] and not g.rank()[1:]
        g.start(now=101)
        for _ in range(3):g.submit('web:@p24','@P24','bad',102)
        assert g.guests.db.execute("select rounds from activity where handle='@p24'").fetchone()==(5,)
        g.submit('cid','Test','hi',102)
        g.identify('cid','@p2')
        assert '@p2' not in dict(g.guests.missing(21))
    assert not g.sleeping('web:@p24',220) and g.sleeping('web:@p24',221)
    s.render(g,221)
    with patch('time.time',return_value=222):
        g.submit('web:@p24','@P24','hi',222)
        assert not g.sleeping('web:@p24',222) and g.woke['web:@p24']==222
    with patch('guests.day',return_value=time.strftime('%Y-%m-%d',time.localtime(time.time()+6*86400))):
        assert g.guests.missing(21) and '@p24' not in dict(g.guests.missing(21))
        g.guests.remember('a','@P24',True)
        g.guests.refresh()
        assert g.guests.rows[0]==('@p24','@P24')
        assert len(set(k for k,_ in g.guests.rows))==21
    with patch('guests.day',return_value=time.strftime('%Y-%m-%d',time.localtime(time.time()+7*86400))):
        assert len(g.guests.rows)==21
        assert len(g.guests.missing(21))==19
    for offset in range(13,19):
        later=time.strftime('%Y-%m-%d',time.localtime(time.time()+offset*86400))
        with patch('guests.day',return_value=later):
            g.guests.remember('a','@P24',True)
            g.guests.refresh()
            if offset<18: assert len(g.guests.rows)==21
    assert g.guests.rows==[('@p24','@P24')]
    g.close()
g=Game(':memory:',False)
g.guests=Guests(BASE/'daily.sqlite')
print('Sleeping:',len(g.guests.missing(21)),'active:',len(g.active))
t=time.time()
s.render(g,t)
s.render(g,t+2).scaledToWidth(540,Qt.SmoothTransformation).save('sleep-preview.png')
g.close()
print('Guests OK')
