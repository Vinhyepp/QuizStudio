import threading,time,tempfile,logging
from pathlib import Path
from unittest.mock import patch
from studio import Studio,QApplication
import media,av

app=QApplication([])
w=Studio()
w.voice.setChecked(False)
w.tick()
feed=w.feed
log=logging.Logger('offline')
with tempfile.TemporaryDirectory() as tmp,patch.object(media,'stream_logger',return_value=log):
    path=Path(tmp)
    h=logging.FileHandler(path/'test.log')
    log.addHandler(h)
    original=media.PacketWriter
    class Cut:
        def mux(self,p):
            raise BrokenPipeError('secret-key')
    calls=[]
    def writer(output):
        calls.append(1)
        return original(Cut() if len(calls)==1 else output)
    stop=threading.Event()
    w.output_stop=stop
    with patch.object(media,'PacketWriter',side_effect=writer),patch.object(media,'_RETRY',(.05,)):
        dest=str(path/'demo.flv')
        t=threading.Thread(target=media.encode,args=(feed,dest,stop,True))
        t.start()
        alarm=healthy=False
        try:
            end=time.monotonic()+6
            while time.monotonic()<end:
                w.tick()
                alarm|=w.stream_alarm
                if 'kb/s' in w.output_label.text() and not w.stream_alarm:
                    healthy=True
                    break
                time.sleep(.025)
        finally:
            stop.set()
            t.join(5)
        w.tick()
        assert alarm and healthy and len(calls)==2 and w.output_stop is None
        with av.open(dest) as f: assert next(f.decode(video=0)).height==1920
    with patch.object(media,'_encode_once',side_effect=TimeoutError('secret-key')) as run:
        with patch.object(media,'_RETRY',(0,)*5):
            media.encode(feed,'secret-key',threading.Event(),True)
            w.tick()
            assert run.call_count==6 and w.stream_alarm and w.output_stop is None
        run.reset_mock()
        stop=threading.Event()
        threading.Timer(.1,stop.set).start()
        media.encode(feed,'secret-key',stop,True)
        w.tick()
        assert run.call_count==1 and not w.stream_alarm
    h.close()
    text=(path/'test.log').read_text()
    assert 'secret-key' not in text and 'sent_kbps' in text and 'BrokenPipeError' in text
    stop=threading.Event()
    threading.Timer(.6,stop.set).start()
    dest=str(path/'demo.mp4')
    media.encode(feed,dest,stop,False)
    with av.open(dest) as f:assert next(f.decode(video=0)).height==1920
    w.close()
    print('Offline recovery, UI alarm, retry cap, cancellation, log safety, MP4 OK')
