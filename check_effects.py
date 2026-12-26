from studio import QApplication,Studio,threading,QTimer,Qt
import media,av,time,tempfile,statistics,sys
from unittest.mock import patch
from pathlib import Path
class SlowOutput:
    def __init__(self,real): self.real=real;self.i=0
    def mux(self,packet):
        self.i+=1
        if self.i%150==0: time.sleep(.74)
        self.real.mux(packet)
class Meter:
    def __init__(self,feed):
        self.source=feed
        self.samples=[]
    def __getattr__(self,name):
        return getattr(self.source,name)
    def next_frame(self):
        im=self.source.next_frame()
        self.samples.append((time.monotonic(),im.cacheKey()))
        return im
app=QApplication([])
w=Studio()
w.voice.setChecked(False)
w.feed.profile=sys.argv[2] if len(sys.argv)>2 else 'balanced'
w.stage.live_width=media.PROFILES[w.feed.profile][1]
w.auto.setChecked(False)
w.g.deck=[('Suy luận','Đồng hồ gõ 6 tiếng trong 10 giây. Nếu các khoảng nghỉ bằng nhau, gõ 12 tiếng mất mấy giây?',['22 giây'])]
w.advance();w.g.end=0;w.advance()
g=w.g;g.bots=[]
for i in range(21):
    g.shop.outfits[str(i)]={layer:13+6*j+(i+j)%6 for j,layer in enumerate(("wings","pet","aura","stand","hat","eyes","bow","fx"))}
    g.submit(str(i),g.people[str(i)][0],'22 giây',g.begin+1+i*.06)
meter=Meter(w.feed)
real=media.PacketWriter
samples=[]
render=w.stage.render
def track(g,now):
    start=time.monotonic()
    im=render(g,now)
    samples.append((start,(time.monotonic()-start)*1000))
    return im
w.stage.render=track
timers=[]
def schedule(ms,fn):
    timer=QTimer();timer.setTimerType(Qt.PreciseTimer);timer.setSingleShot(True);timer.timeout.connect(fn);timer.start(ms);timers.append(timer)
dest=sys.argv[1] if len(sys.argv)>1 else 'effects-test.flv'
stop=threading.Event()
def reveal():
    global zero
    zero=time.monotonic()
    w.advance()
with patch.object(media,'PacketWriter',side_effect=lambda output:real(SlowOutput(output))):
    th=threading.Thread(target=media.encode,args=(meter,dest,stop,True));th.start()
    schedule(2500,reveal)
    schedule(23500,stop.set)
    schedule(24600,app.quit)
    app.exec()
    th.join()
for name,a,b in [('question',-2,0),('effects',0,3.7),('scroll',4,16.25),('top',16.25,20.5)]:
    draws=[(t,d) for t,d in samples if a<=t-zero<b]
    frames=[k for t,k in meter.samples if a<=t-zero<b]
    ms=sorted(d for _,d in draws)
    print(name,'frames',len(frames),'repeat',len(frames)-len(set(frames)),'render p95/max',round(ms[int(.95*len(ms))],1),round(max(ms),1),'gap',round(max(y[0]-x[0] for x,y in zip(draws,draws[1:]))*1000,1))
with av.open(dest) as f: ts=[frame.time for frame in f.decode(video=0)]
with av.open(dest) as f: audio=[frame.time for frame in f.decode(audio=0)]
print('frames',len(ts),'gap',max(y-x for x,y in zip(ts,ts[1:])), 'av',abs(ts[-1]-audio[-1]))
assert len(ts)>680 and abs(ts[-1]-audio[-1])<.15

with av.open(dest) as f:
    v=f.streams.video[0]
    assert (v.width,v.height)==media.PROFILES[w.feed.profile][1:3]
    print(v.width,v.height,'video kbps',round(sum(pkt.size for pkt in f.demux(v))*8/ts[-1]/1000))
