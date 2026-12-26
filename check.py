from studio import *
from tempfile import TemporaryDirectory
from media import speech
from unittest.mock import patch
import av
def test_game():
    with TemporaryDirectory() as d:
        path=d+'/test.db'
        g=Game(path,False)
        g.deck=[('Đuổi hình bắt chữ','Ghép hai hình',['Cá ngựa'])]
        g.start(now=100)
        assert g.submit('u','An','ca ngua',99)==None
        assert g.submit('u','An','CA NGUA',100)==10
        assert g.submit('u','An','Cá ngựa',102)==None
        assert g.submit('a','A','sai',102)==0
        assert g.submit('a','A','sai',102)==0
        assert g.submit('a','A','sai',102)==0
        assert g.submit('a','A','Cá ngựa',103) is None
        assert g.attempts['a']==3 and len(g.sent)==2
        assert g.submit('b','B','cá ngựa!',105)==7
        assert g.end==145
        assert g.submit('c','C','hi',106) is None
        assert g.submit('c','C','sai',106)==0
        assert g.submit('c','C','ca ngua',106)==5
        assert g.submit('c','C','ca ngua',106) is None
        assert g.attempts['c']==2
        assert g.submit('d','D','sai',107)==0
        assert g.submit('d','D','sai',107)==0
        assert g.submit('d','D','ca ngua',107)==3
        assert g.times['d']==7
        assert g.submit('l','L','ca ngua',144.99)==2
        assert g.submit('late','Late','ca ngua',145) is None
        g.close()
        g=Game(path,False)
        assert g.people['u'][1]==10
        g.identify('u','@Quiz_VietNam')
        g.close()
        g=Game(path,False)
        assert g.people['u']==['@Quiz_VietNam',10]
        g.start()
        assert not g.attempts
        first=g.question
        for _ in range(len(g.bank)*2):
            assert g.submit('u','An',g.question[2][0],g.begin)==10
            prev=g.question
            g.start()
            assert prev!=g.question
        g.close()
    print('game ok')

def test_chat():
    done=threading.Event()
    q=queue.Queue()
    msg={'id':'a','authorDetails':{'channelId':'c','displayName':'Test'},'snippet':{'type':'textMessageEvent','publishedAt':'2026-12-16T00:00:00Z','textMessageDetails':{'messageText':'ca ngua'}}}
    data=iter([{'items':[{'liveStreamingDetails':{'activeLiveChatId':'abc'}}]},{'items':[msg],'nextPageToken':'a','pollingIntervalMillis':1000},{'items':[msg,dict(msg,id='b')]}])
    with patch('media.lookup'), patch('requests.Session.get') as get:
        get.return_value.json.side_effect=lambda:next(data)
        chat('video','key',done,q)
    assert [e[0] for e in list(q.queue)]==['chat','history','poll','answer','poll','chatend']
    from media import lookup
    with patch('requests.get') as get:
        get.return_value.json.return_value={'items':[{'id':'c','snippet':{'customUrl':'@Quiz_VietNam'}},{'id':'b','snippet':{'customUrl':'oldname'}}]}
        lookup(['c','b'],'fake',done,q)
        assert q.queue[-1][2]=={'c':'@Quiz_VietNam'}
    print('chat mock ok')
if __name__=='__main__':
    test_game()
    test_chat()
    app=QApplication([])
    w=Studio()
    w.duration.setValue(12)
    w.auto.setChecked(False)
    w.show()
    w.g.deck=[('Đuổi hình bắt chữ','Ghép hai hình',['Cá ngựa'])]
    w.go.click()
    w.output(False)
    def send():
        w.answer.setText('ca ngua')
        w.receive()
        assert w.g.wins['local:khách']==10
    QTimer.singleShot(3800,send)
    QTimer.singleShot(6000,lambda:w.grab().save(str(BASE/'ui.png')))
    QTimer.singleShot(15800,w.stop_output)
    QTimer.singleShot(17100,w.close)
    app.exec()
    print(w.output_label.text())
    assert 'Đã lưu' in w.output_label.text()
    file=BASE/w.output_label.text()[7:]
    with av.open(str(file)) as f:
        assert f.streams.video[0].frames>420
        assert max(float(frame.to_ndarray().max()) for frame in f.decode(audio=0))>.005
    print('recording ok',file)
