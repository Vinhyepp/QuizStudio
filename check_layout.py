from studio import *
from stage import font
from prompt_layout import layout,QFontMetricsF
from unittest.mock import patch
app=QApplication([])
w=Studio()
w.bank_choice.setCurrentIndex(1)
w.voice.setChecked(False)
w.chat_ready=True
w.g.demo=False
g=w.g
g.deck=[next(q for q in g.bank if 'lượt đi 30 km/h' in q[1])]
with patch('time.time',return_value=97): w.advance()
with patch('time.time',return_value=100): w.tick()
with patch('time.time',return_value=144.9):
 w.tick()
 assert g.phase=='open'
 w.feed.picture.copy(0,100,1080,430).save('wrap-check.png')
with patch('time.time',return_value=145):
 w.tick()
 assert g.phase=='result' and g.grace==5
 assert not g.submit('x','X',g.question[2][0],145)
with patch('time.time',return_value=149.9):
 assert g.submit('y','Y',g.question[2][0],144.9)==10
 w.tick()
with patch('time.time',return_value=150):
 assert g.submit('z','Z',g.question[2][0],144.8) is None
 w.tick()
print('Timer OK')
sizes=[]
for cat,q,_ in g.bank:
 size,lines,h=layout(q,font)
 assert ' '.join(lines)==q and len(lines)*h<=222 and all(QFontMetricsF(font(size)).horizontalAdvance(x)<=934 for x in lines),q
 assert all(not x.startswith('h ') for x in lines)
 sizes.append(size)
 if 'lượt đi 30 km/h' in q or 'Hai chuông cùng reo' in q and '9 và 10' in q: print(size,lines)
print(len(sizes),min(sizes),max(sizes))
w.close()
