import tempfile,time
from pathlib import Path
from studio import Studio,QApplication,Game
from mc_voice import number_line
from unittest.mock import patch
app=QApplication([])
w=Studio()
w.show()
w.timer.stop()
w.voice.setChecked(False)
w.g.close()
with tempfile.TemporaryDirectory() as d:
    db=Path(d)/'g.db'
    g=w.g=Game(db,False)
    g.select_bank('quiz-school.txt')
    g.use_fresh_bank(':memory:')
    w.tabs.setCurrentIndex(4)
    app.processEvents()
    w.tick()
    assert w.quiz_list.count()==1000
    w.quiz_find.setText('bao nhieu')
    w.tick()
    assert 0<w.quiz_list.count()<1000
    w.quiz_find.clear()
    w.quiz_answers.setChecked(True)
    with patch.object(w,'say') as say:
        for i in range(21):
            t=time.time()
            w.advance()
            assert g.phase=='countdown' and 2.9<g.end-t<3.2
            say.assert_called_with(number_line(i%20+1))
            g.submit('u','@Mai','test',time.time())
            for cmd in ('!nữ','!tóc xoăn','!da 5'):g.submit('u','@Mai',cmd,time.time())
            w.tick()
            assert g.looks['@mai']==(1,3,4)
            assert g.deck[-1][2][0] in w.quiz_list.item(0).text()
            if i==0:w.stage.render(g).scaledToWidth(360).save('countdown-test.png')
            g.end=time.time()-1
            w.tick()
            assert g.phase=='open' and g.end-g.begin==(60 if i==19 else 45) and g.number==i%20+1
            g.submit('u','@Mai','!tóc 4',time.time())
            assert not g.attempts
            g.submit('u','@Mai',g.question[2][0],time.time())
            assert g.wins['u']==(20 if i==19 else 10)
            w.advance()
            if i==19:w.advance()
    g.close()
    w.g=Game(db,False)
    assert w.g.looks['@mai']==(1,3,4)
    w.g.submit('u','@Mai','!reset',time.time())
    assert w.g.looks['@mai']==(-1,-1,-1)
    w.close()
print('Countdown, seasons, avatar persistence, list OK')
