from studio import Studio,QApplication
from banter import Banter,LINES,REACTIONS,reaction
from unittest.mock import patch
from game import Game
import numpy as np
app=QApplication([])
w=Studio()
w.chat_ready=True
w.g.demo=False
w.mc.setCurrentIndex(2)
for case in ['empty','missed','late','only','two']:
    g=w.g
    g.start(now=100)
    answer=g.question[2][0]
    if case in ('missed','only'):g.submit('a','@Mai','zzz',101)
    if case in ('only','two'):g.submit('b','@MinhAnh',answer,102)
    if case=='two':g.submit('c','@Hà',answer,103)
    with patch.object(w.feed,'say') as say,patch('time.time',return_value=145) as clock:
        w.tick()
        assert say.call_count==1
        clock.return_value=149.9
        if case=='late':g.submit('d','@Lan',answer,104)
        w.tick()
        assert say.call_count==1
        clock.return_value=150
        w.tick()
        text,voice=say.call_args.args
        print(case,text)
        assert say.call_count==2 and voice=='An'
        if case in ('empty','missed'): assert text in REACTIONS[case]
        if case=='late': assert 'Lan' in text
        if case in ('only','two'):assert 'Minh Anh' in text
        if case=='two':assert 'Hà' in text
        assert g.end>=154
        w.tick()
        assert say.call_count==2
        if g.finishers: assert 'Minh Anh' not in reaction(g,'off',{})
b=Banter()
b.voice='HoaiMy'
for k,v in LINES.items():
    for line in v: b.ready['HoaiMy',line]=np.zeros(48000)
g.start(now=200)
b.slots=[14,27]
assert b.take(g,214,214) is None
assert b.take(g,216,214) is not None and b.recent[-1] in LINES['quiet']
g.submit('a','@Mai',g.question[2][0],218)
assert b.take(g,227,218) is not None and b.recent[-1] in LINES['winning']
b.slots=[34]
assert b.take(g,234,218) is None
w.close()
print('OK')
