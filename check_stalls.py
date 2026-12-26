from studio import QApplication,Studio,threading,QTimer
import media,av,time,tempfile
from unittest.mock import patch
class SlowOutput:
    def __init__(self,real): self.real=real;self.i=0
    def mux(self,packet):
        self.i+=1
        if self.i%150==0: time.sleep(.74)
        self.real.mux(packet)
app=QApplication([])
w=Studio();w.advance()
real=media.PacketWriter
with tempfile.TemporaryDirectory() as tmp:
    dest=tmp+'/demo.flv'
    stop=threading.Event()
    with patch.object(media,'PacketWriter',side_effect=lambda output:real(SlowOutput(output))):
        th=threading.Thread(target=media.encode,args=(w.feed,dest,stop,True)); th.start()
        QTimer.singleShot(16100,stop.set)
        QTimer.singleShot(17300,app.quit)
        app.exec()
        th.join()
    with av.open(dest) as f: vs=[i.time for i in f.decode(video=0)]
    with av.open(dest) as f: aud=[i.time for i in f.decode(audio=0)]
    print(len(vs),max(b-a for a,b in zip(vs,vs[1:])),abs(vs[-1]-aud[-1]))
    assert len(vs)>462 and abs(vs[-1]-aud[-1])<.15
