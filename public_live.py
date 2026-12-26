import os,time,threading,datetime,sys
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from studio import QApplication,QTimer,GoogleReader,encode
from onair import PublicStudio as Studio
from urllib.parse import urlsplit

def log(s):
    print(s,flush=True)

def watch_broadcast(b,vid,safe,stop,started,started_game,ready):
    import json,re
    last=''
    delay=4
    while not stop.wait(delay):
        try:
            state=b.list(part='status,snippet',id=vid).execute(num_retries=1)['items'][0]
            if stop.is_set(): return
            if not safe(state):
                log('Channel or visibility changed. Stopping.')
                stop.set()
                return
            status=state['status']['lifeCycleStatus']
        except Exception as err:
            code=getattr(getattr(err,'resp',None),'status',0)
            reason=type(err).__name__
            if isinstance(err,HttpError):
                try:
                    value=json.loads(err.content)['error']['errors'][0]['reason']
                    if re.fullmatch('[a-zA-Z0-9_.-]{1,64}',value): reason=value
                except (ValueError,TypeError,KeyError,IndexError): pass
            delay=300 if reason in ('quotaExceeded','dailyLimitExceeded') else min(120,delay*2)
            if not started_game.is_set():
                if time.monotonic()-started>85:
                    log('Startup verification timed out')
                    stop.set()
                    return
                delay=min(8,delay)
            log(f'Monitor HTTP {code} {reason}, retry in {delay}s')
            continue
        delay=30 if status=='live' else 4
        if status!=last:
            log(status)
            last=status
        if status=='live' and not started_game.is_set():
            started_game.set()
            ready.set()
        if status in ('complete','revoked') or (not started_game.is_set() and time.monotonic()-started>85):
            stop.set()
            return

def run():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--public-minutes',type=int,required=True,choices=[0,60,120,240])
    parser.add_argument('--fresh',action='store_true')
    parser.add_argument('--new-bank',action='store_true')
    args=parser.parse_args()
    minutes=args.public_minutes
    client=Path(os.environ['LOCALAPPDATA'])/'VienBiYouTube'/'client_secret.json'
    flow=InstalledAppFlow.from_client_secrets_file(str(client),['https://www.googleapis.com/auth/youtube'])
    reader=GoogleReader()
    log('Google sign-in')
    reader.creds=flow.run_local_server(host='127.0.0.1',port=0,timeout_seconds=240,authorization_prompt_message=None,
        success_message='QuizStudio: Return to the app. Channel and visibility will be verified.',prompt='select_account',access_type='offline')
    api=build('youtube','v3',credentials=reader.creds,cache_discovery=False)
    mine=api.channels().list(part='snippet',mine=True).execute()['items']
    if len(mine)!=1 or mine[0]['snippet'].get('customUrl','').lower()!='@bichamnot':
        log('Wrong channel. Stopped.');return 2
    cid=mine[0]['id']
    b=api.liveBroadcasts()
    if b.list(part='id',broadcastStatus='active',broadcastType='all').execute().get('items'):
        log('Existing live. Stopped.');return 3
    log('Verified @BiChamNot')
    app=QApplication([])
    w=Studio()
    w.demo.setChecked(False)
    if args.new_bank:
        from studio import BASE as quiz_base
        w.bank_choice.addItem('Tổng hợp · 20 chủ đề','quiz-school.txt')
        w.bank_choice.setCurrentIndex(w.bank_choice.count()-1)
        g=w.g
        g.use_fresh_bank(quiz_base/'question-history.sqlite')
        if not g.bank: log('No fresh questions');return 6
        w.bank_choice.setEnabled(False)
        log(f'Fresh questions: {len(g.bank)}')
    elif args.fresh:
        w.bank_choice.addItem('Dễ · 379 câu mới','cauhoi-tiep.txt')
        w.bank_choice.setCurrentIndex(w.bank_choice.count()-1)
        if w.g.bank_file!='cauhoi-tiep.txt' or len(w.g.bank)!=379: raise ValueError('Invalid bank')
        log('Fresh bank: 379')
    w.reader=reader
    w.tabs.setCurrentIndex(0)
    w.setWindowTitle('QuizStudio • @BiChamNot • CÔNG KHAI')
    w.tick()
    start=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=1)).strftime('%Y-%m-%dT%H:%M:%SZ')
    data={'snippet':{'title':'Đấu trường tri thức 🔴 Đố vui tiếng Việt | Gõ đáp án vào chat để lên bảng xếp hạng', 'description':'Đố vui, ghép chữ và kiến thức đời sống. Mỗi câu có tối đa 3 lượt liên tiếp, đúng thì khóa lượt. Có thể gõ không dấu. Tên và điểm người chơi được hiển thị trên sân khấu.','scheduledStartTime':start},
          'status':{'privacyStatus':'public'},
          'contentDetails':{'enableAutoStart':True,'enableAutoStop':True,'latencyPreference':'ultraLow','monitorStream':{'enableMonitorStream':False}}}
    event=b.insert(part='snippet,status,contentDetails',body=data).execute()
    vid=event['id']
    link='https://www.youtube.com/watch?v='+vid
    log(link)
    def safe(e):
        return e['snippet']['channelId']==cid and e['status']['privacyStatus']=='public'
    if not safe(event): return 4
    stream=api.liveStreams().insert(part='snippet,cdn,contentDetails',body={'snippet':{'title':'QuizStudio Live '+vid},
        'cdn':{'ingestionType':'rtmp','resolution':'1080p','frameRate':'30fps'},'contentDetails':{'isReusable':False}}).execute()
    info=stream['cdn']['ingestionInfo']
    addr=info['rtmpsIngestionAddress']
    assert urlsplit(addr).scheme=='rtmps' and urlsplit(addr).hostname=='a.rtmps.youtube.com'
    bound=b.bind(part='status,snippet,contentDetails',id=vid,streamId=stream['id']).execute()
    if not safe(bound) or bound['contentDetails']['boundStreamId']!=stream['id'] or not bound['contentDetails'].get('enableAutoStop'): return 5
    w.video.setText(link)
    w.video.setReadOnly(True)
    w.key.setEnabled(False)
    w.show()
    w.output_stop=threading.Event()
    stop=w.output_stop
    w.sync()
    w.onair.setEnabled(False)
    w.output_label.setText('Đang kết nối YouTube…')
    encoder=threading.Thread(target=encode,args=(w.feed,addr.rstrip('/')+'/'+info['streamName'],stop,True))
    encoder.start()
    started=time.monotonic()
    ready=threading.Event()
    started_game=threading.Event()
    monitor=threading.Thread(target=watch_broadcast,args=(b,vid,safe,stop,started,started_game,ready),daemon=True)
    monitor.start()
    last_report=[None]
    retry=[0]
    timer=QTimer()
    def check():
        report=(w.chat_ready,w.chat_count,w.g.number,len(w.g.wins))
        if report[0]!= (last_report[0] or (None,))[0] or report[2]!=(last_report[0] or (0,0,None))[2]:
            last_report[0]=report
            log('Chat, messages, question, correct: '+str(report))
            if not report[0]: log('Chat: '+w.chat_label.text()[:100])
        if minutes and time.monotonic()-started>=minutes*60: stop.set()
        if not encoder.is_alive():
            log('Encoder stopped: '+w.output_label.text())
            w.close()
        elif ready.is_set():
            ready.clear()
            w.toggle_chat()
            w.wait_for_players()
            log('Lobby started: 45s')
            retry[0]=time.monotonic()+30
        elif started_game.is_set() and not stop.is_set() and not w.chat_stop and time.monotonic()>retry[0]:
            retry[0]=time.monotonic()+30
            w.toggle_chat()
    timer.timeout.connect(check);timer.start(500)
    result=app.exec()
    stop.set()
    encoder.join(timeout=10)
    monitor.join(timeout=3)
    if monitor.is_alive(): b=build("youtube","v3",credentials=reader.creds,cache_discovery=False).liveBroadcasts()
    for _ in range(4):
        status=b.list(part='status',id=vid).execute()['items'][0]['status']['lifeCycleStatus']
        log('Final '+status)
        if status=='complete': break
        if status=='live':
            b.transition(broadcastStatus='complete',id=vid,part='status').execute()
        time.sleep(4)
    return result

if __name__=='__main__':
    try: sys.exit(run())
    except HttpError as e:
        log(str(e.resp.status)+' '+e.reason[:180]);sys.exit(1)
    except Exception as e:
        import traceback
        log(type(e).__name__+' line '+str(traceback.extract_tb(e.__traceback__)[-1].lineno));sys.exit(1)
