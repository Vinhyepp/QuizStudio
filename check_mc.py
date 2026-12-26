from unittest.mock import patch
from studio import Studio,QApplication
from mc_voice import podium
from media import speech
import numpy as np

app=QApplication([])
w=Studio()
w.chat_ready=True
g=w.g
g.demo=False
g.start(now=100)
answer=g.question[2][0]
for i,name in enumerate(['@MinhAnh','@Bảo_Long','@Lan']):
    g.submit("test"+str(i),name,answer,105+i)
with patch.object(w.feed,'say') as say:
    with patch('time.time',return_value=145):
        w.tick()
    with patch('time.time',return_value=149.9):
        assert g.submit('late','@Đoàn_VănSang',answer,102)==10
        w.tick()
        assert say.call_count==1
    with patch('time.time',return_value=150):
        w.tick()
        line=podium(g)
        assert line=='Xin chúc mừng người về nhất, Đoàn Văn Sang. Hạng nhì, Minh Anh. Hạng ba, Bảo Long'
        praise,voice=say.call_args.args
        assert voice=='HoaiMy' and '4 bạn' in praise
        assert praise.index('Đoàn Văn Sang')<praise.index('Minh Anh')<praise.index('Bảo Long')
        assert 'Lan' not in praise
        assert len(speech(line))>48000
        w.feed.events.put(('audio',w.feed.voice_id,np.zeros(48000*9,dtype='int16')))
        w.tick()
        assert g.end>=159 and say.call_count==2
    with patch('time.time',return_value=158):
        w.tick()
        assert g.phase=='result'
w.close()
print('MC OK')

