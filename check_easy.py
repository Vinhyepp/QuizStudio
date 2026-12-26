from studio import *
from stage import font
from prompt_layout import layout,QFontMetricsF
import numpy as np
app=QApplication([])
w=Studio()
w.bank_choice.setCurrentIndex(0)
g=w.g
assert len(g.bank)==400
seen=set()
for i in range(400):
 g.start()
 k,q,b=g.question
 assert norm(q) not in seen
 seen.add(norm(q))
 assert g.submit('test','Test',b[-1],g.begin+1)==10
 assert narration(g.question)
 size,lines,h=layout(q,font)
 assert ' '.join(lines)==q and len(lines)*h<=222 and all(QFontMetricsF(font(size)).horizontalAdvance(x)<=934 for x in lines),q
 g.reveal()
print('400 OK')
f=w.feed
a=f.mix(0,1600,1600)
f.audio=(0,np.zeros(48000,dtype='int16'))
b=f.mix(0,1600,1600)
print('duck',b.std()/a.std())
assert .21<b.std()/a.std()<.23
w.music.setChecked(False)
assert not f.mix(0,1600,1600).any()
w.music.setChecked(True)
assert np.array_equal(f.mix(0,len(f.track)-800,1600)[800:],f.track[:800])
w.close()
