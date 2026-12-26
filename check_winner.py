from studio import Studio,QApplication
from unittest.mock import patch
app=QApplication([])
w=Studio()
w.talk.setChecked(False)
g=w.g
g.demo=False
with patch.object(w.feed,'say') as say:
    for mode in ('online','first'):
        w.names.setCurrentIndex(w.names.findData(mode))
        g.start(now=100)
        g.submit('a','@HaiNam',g.question[2][0],105)
        g.submit('b','@Lan',g.question[2][0],106)
        with patch('time.time',return_value=145) as clock:
            w.tick()
            clock.return_value=148
            w.tick()
            line,voice=say.call_args.args
            assert voice=='HoaiMy' and 'Hai Nam' in line and ('nhất' in line or 'đầu tiên' in line) and 'mười điểm' in line.lower()
            assert ('Lan' in line)==(mode=='online')
            w.feed.events.put(('voice_error',w.feed.voice_id))
            w.tick()
            assert 'Hai Nam' in say.call_args.args[0] and not w.retry_praise
            n=say.call_count
            w.feed.events.put(('voice_error',w.feed.voice_id))
            w.tick()
            assert n==say.call_count
w.close()
print('Winner OK')

