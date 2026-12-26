import mc_voice as m
from media import Feed
from tempfile import TemporaryDirectory
from unittest.mock import patch
from pathlib import Path
import numpy as np
from game import questions
a=np.full(48000,412,dtype='<i2')
with TemporaryDirectory() as d,patch.object(m,'_folder',Path(d)),patch.object(m,'_log'),patch.object(m,'download',side_effect=[TimeoutError(),TimeoutError(),a,a]) as dl:
    q=m.narration(questions('cauhoi-tiep.txt')[0])
    first=m.prepare(q,'HoaiMy',True)[1]
    assert isinstance(first.exception(timeout=4),TimeoutError)
    f=Feed()
    f.reading_question=True
    f.say(q)
    kind,key,audio=f.events.get(timeout=4)
    assert kind=='audio' and np.array_equal(audio,a) and dl.call_count==3
    m._cache.clear()
    f.say(q)
    assert f.events.get(timeout=2)[0]=='audio' and dl.call_count==3
    f.reading_question=False
    f.say('Chúc mừng Mai')
    assert f.events.get(timeout=2)[0]=='audio'
    assert len(list(Path(d).glob('*.pcm')))==1
    print('Retry, offline replay and no name files OK')

    deck=questions('cauhoi-tiep.txt')[:3]
    first=deck[0]
    m.choose_question(deck,'HoaiMy',False)
    assert deck[-1]==first and len(deck)==3
    f.reading_question=True
    f.backup=True
    from concurrent.futures import Future
    failed=Future()
    failed.set_exception(TimeoutError())
    with patch('media.prepare',return_value=('Đọc thử câu hỏi',failed)):
        f.say('Đọc thử câu hỏi')
        assert f.events.get(timeout=5)[0]=='backup'
        kind,key,data=f.events.get(timeout=4)
        assert kind=='audio' and len(data)>10000 and np.any(data)
    print('Cached selection and Windows recovery OK')
