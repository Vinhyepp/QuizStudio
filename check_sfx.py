import wave,numpy as np
from unittest.mock import patch
from studio import Studio,QApplication
from media import Feed
app=QApplication([])
w=Studio()
w.voice.setChecked(False)
w.demo.setChecked(False)
w.g.demo=True
g=w.g
with patch('time.monotonic',return_value=100):
    w.submit('new','An','hello',0)
    assert w.feed.cues[-1][1] is w.feed.clips['join']
    w.advance();w.g.end=0;w.advance()
    g.bots=[]
    assert w.feed.cues[0][0]==135
with patch('time.monotonic',return_value=101):
    for i in range(500):
        w.submit(str(i),'Test','sai',g.begin+1)
    assert len(w.feed.cues)==2
    assert w.feed.cues[-1][1] is w.feed.clips['pop']
    w.submit('new','An',g.question[2][0],g.begin+2)
    w.advance()
    assert len(w.feed.cues)==1 and w.feed.cues[0][1] is w.feed.clips['reveal']
with patch('time.time',return_value=g.revealed+4.1):
    w.tick()
    w.tick()
    assert w.winner_played and sum(a is w.feed.clips['win'] for _,a in w.feed.cues)==1
w.close()
f=Feed()
for t,name in [(0.25,'join'),(1,'pop'),(1.4,'pop'),(2,'clock'),(12,'reveal'),(14,'win')]:
    with patch('time.monotonic',return_value=100+t): f.cue(name)
f.cues=tuple((100+t,f.clips[n]) for t,n in [(0.25,'join'),(1,'pop'),(1.4,'pop'),(2,'clock'),(12,'reveal'),(14,'win')])
f.music=False
assert not f.mix(100,round(2.5*48000),1600).any()
assert f.mix(100,round(7.5*48000),1600).any()
f.effects_enabled=False
assert not f.mix(100,48000,1600).any()
f.effects_enabled=True
a=f.mix(100,48000,1600)
f.audio=(100,np.zeros(96000,dtype=np.int16))
assert .20<f.mix(100,48000,1600).std()/a.std()<.24
f.audio=(0,np.array([]))
f.music=True
out=np.concatenate([f.mix(100,i*1600,1600) for i in range(17*30)])
assert np.abs(out.astype(float)).max()<32767
with wave.open('demo-hieu-ung.wav','wb') as file:
    file.setparams((1,2,48000,0,'NONE','NONE'))
    file.writeframes(out.tobytes())
print('OK peak',max(abs(out)))
