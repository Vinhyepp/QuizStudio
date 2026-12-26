import threading,time,queue
from unittest.mock import Mock,patch
from httplib2 import Response
from public_live import watch_broadcast,HttpError
from media import chat
def test(end):
    b=Mock()
    stop=threading.Event()
    live=threading.Event()
    ready=threading.Event()
    good={'items':[{'status':{'lifeCycleStatus':'live','privacyStatus':'public'}}]}
    err=HttpError(Response({'status':'403'}),b'{"error":{"errors":[{"reason":"quotaExceeded"}]}}')
    b.list.return_value.execute.side_effect=[good,err,TimeoutError(),good,end]
    with patch.object(stop,'wait',side_effect=lambda delay:stop.is_set()) as wait:
        watch_broadcast(b,'test',lambda s:s['status']['privacyStatus']=='public',stop,time.monotonic(),live,ready)
    assert stop.is_set() and ready.is_set() and b.list.call_count==5
    assert wait.call_args_list[2].args==(300,)
for status,privacy in [('complete','public'),('live','private')]:
    test({'items':[{'status':{'lifeCycleStatus':status,'privacyStatus':privacy}}]})
q=queue.Queue()
done=threading.Event()
def response(data):
    r=Mock(ok=True)
    r.json.return_value=data
    return r
msg={'id':'1','authorDetails':{'channelId':'a','displayName':'@A'},'snippet':{'type':'textMessageEvent','publishedAt':'2026-12-16T00:00:00Z','textMessageDetails':{'messageText':'OK'}}}
import requests
with patch.object(done,'wait',return_value=False),patch('requests.Session.get',side_effect=[response({'items':[{'liveStreamingDetails':{'activeLiveChatId':'abc'}}]}),response({'items':[msg],'nextPageToken':'abc'}),requests.Timeout(),response({'items':[msg,dict(msg,id='2')]})]) as get:
    chat('video','key',done,q)
    assert get.call_args.kwargs['params']['pageToken']=='abc'
    assert [e[0] for e in q.queue].count('answer')==1
print('Recovery OK')
