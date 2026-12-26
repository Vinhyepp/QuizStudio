import os,time,threading,datetime,sys
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from studio import QApplication,Studio,QTimer,GoogleReader,encode
from urllib.parse import urlsplit

def log(s):
    print(s,flush=True)

def run():
    client=Path(os.environ['LOCALAPPDATA'])/'VienBiYouTube'/'client_secret.json'
    flow=InstalledAppFlow.from_client_secrets_file(str(client),['https://www.googleapis.com/auth/youtube'])
    reader=GoogleReader()
    log('Google sign-in')
    reader.creds=flow.run_local_server(host='127.0.0.1',port=0,timeout_seconds=240,authorization_prompt_message=None,
        success_message='QuizStudio: Return to the app. Channel and visibility will be verified.',prompt='select_account',access_type='online')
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
    w.reader=reader
    w.tabs.setCurrentIndex(2)
    w.setWindowTitle('QuizStudio • @BiChamNot • Không công khai • 5 phút')
    w.tick()
    start=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=12)).strftime('%Y-%m-%dT%H:%M:%SZ')
    data={'snippet':{'title':'Đấu trường tri thức | Thử nghiệm quiz tiếng Việt','scheduledStartTime':start},
          'status':{'privacyStatus':'unlisted'},
          'contentDetails':{'enableAutoStart':True,'enableAutoStop':True,'latencyPreference':'ultraLow','monitorStream':{'enableMonitorStream':False}}}
    event=b.insert(part='snippet,status,contentDetails',body=data).execute()
    vid=event['id']
    link='https://www.youtube.com/watch?v='+vid
    log(link)
    def safe(e):
        return e['snippet']['channelId']==cid and e['status']['privacyStatus']=='unlisted'
    if not safe(event): return 4
    stream=api.liveStreams().insert(part='snippet,cdn,contentDetails',body={'snippet':{'title':'QuizStudio test '+vid},
        'cdn':{'ingestionType':'rtmp','resolution':'1080p','frameRate':'30fps'},'contentDetails':{'isReusable':False}}).execute()
    info=stream['cdn']['ingestionInfo']
    addr=info['rtmpsIngestionAddress']
    assert urlsplit(addr).scheme=='rtmps' and urlsplit(addr).hostname=='a.rtmps.youtube.com'
    bound=b.bind(part='status,snippet,contentDetails',id=vid,streamId=stream['id']).execute()
    if not safe(bound) or bound['contentDetails']['boundStreamId']!=stream['id'] or not bound['contentDetails'].get('enableAutoStop'): return 5
    w.video.setText(link)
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
    def monitor():
        last=''
        try:
            while not stop.wait(4):
                state=b.list(part='status,snippet',id=vid).execute()['items'][0]
                if not safe(state): stop.set();return
                status=state['status']['lifeCycleStatus']
                if status!=last:
                    log(status)
                    last=status
                if status=='live' and not started_game.is_set():
                    started_game.set()
                    ready.set()
                if status in ('complete','revoked') or (not started_game.is_set() and time.monotonic()-started>85):
                    stop.set();return
        except Exception as err:
            log(type(err).__name__)
            stop.set()
    started_game=threading.Event()
    threading.Thread(target=monitor,daemon=True).start()
    last_report=[None]
    timer=QTimer()
    def check():
        report=(w.chat_ready,w.chat_count,w.g.number,len(w.g.wins))
        if report!=last_report[0]:
            last_report[0]=report
            log('Chat, messages, question, correct: '+str(report))
        if time.monotonic()-started>=300: stop.set()
        if not encoder.is_alive():
            log('Encoder stopped: '+w.output_label.text())
            w.close()
        elif ready.is_set():
            ready.clear()
            w.toggle_chat()
            w.wait_for_players()
            log('Lobby started: 45s')
    timer.timeout.connect(check);timer.start(500)
    result=app.exec()
    stop.set()
    encoder.join(timeout=10)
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
