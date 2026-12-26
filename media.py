import threading,time,queue,datetime,wave
from collections import deque
from fractions import Fraction
from pathlib import Path
import av,numpy as np,requests
import pythoncom,win32com.client
from game import BASE
from mc_voice import prepare,_log
from effects import sounds

def speech(text):
    pythoncom.CoInitialize()
    try:
        wc=win32com.client
        c=wc.Dispatch('SAPI.SpObjectTokenCategory')
        c.SetId(r'HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech_OneCore\Voices',False)
        v=wc.Dispatch('SAPI.SpVoice')
        v.Voice=next(t for t in c.EnumerateTokens() if 'viVN' in t.Id)
        s=wc.Dispatch('SAPI.SpMemoryStream')
        s.Format.Type=22
        v.AudioOutputStream=s
        v.Speak(text,16)
        a=np.frombuffer(bytes(s.GetData()),dtype='<i2')
        if not len(a): raise ValueError()
        return np.interp(np.arange(0,len(a),22050/48000),np.arange(len(a)),a).astype('<i2')
    finally: pythoncom.CoUninitialize()

# Display label, video dimensions, average and peak video rates (kb/s).
PROFILES={
    'balanced':('Cân bằng',720,1280,1800,1950),
    'low':('Mạng yếu',720,1280,1200,1300),
    'hd':('Chi tiết',1080,1920,2700,3000),
}

class Feed:
    def __init__(self):
        self.profile='hd'
        self.audio=(0,np.array([],dtype='<i2'))
        self._picture=None
        self._frames=deque(maxlen=2)
        self.events=queue.Queue()
        self.backup=False
        self.question_wait=12
        self.reading_question=False
        self.voice_id=0
        self.voice_pending=None
        self.music=True
        self.effects_enabled=True
        self.clips=sounds()
        self.cues=()
        self.next_pop=0
        with wave.open(str(BASE/'nhac-nen.wav'),'rb') as src:
            self.track=np.frombuffer(src.readframes(src.getnframes()),dtype='<i2')
    def cue(self,name,delay=0):
        now=time.monotonic()
        if name in ('join','pop'):
            if not self.effects_enabled or now<self.next_pop: return
            self.next_pop=now+.25
        clip=self.clips[name]
        self.cues=tuple((t,a) for t,a in self.cues if t+len(a)/48000>now-.5)+((now+delay,clip),)
    def mix(self,origin,start,count):
        when,sound=self.audio
        ix=start-round((when-origin)*48000)
        pcm=np.zeros(count,dtype=np.float32)
        if self.music:
            pos=start%len(self.track)
            n=min(count,len(self.track)-pos)
            pcm[:n]=self.track[pos:pos+n]
            if n<count: pcm[n:]=self.track[:count-n]
        if self.effects_enabled:
            for at,clip in self.cues:
                i=start-round((at-origin)*48000)
                if -count<i<len(clip):
                    chunk=clip[max(i,0):i+count]
                    offset=max(0,-i)
                    pcm[offset:offset+len(chunk)]+=chunk
        if len(sound) and ix+count>0 and ix<len(sound)+24000:
            x=np.arange(count,dtype=np.float32)+ix
            duck=np.clip(np.minimum(x/1200,(len(sound)+24000-x)/24000),0,1)
            pcm*=1-.78*duck
        if -count<ix<len(sound):
            part=sound[max(0,ix):ix+count]
            offset=max(0,-ix)
            pcm[offset:offset+len(part)]+=part
        return np.clip(pcm,-32768,32767).astype('<i2')
    @property
    def picture(self):
        return self._picture
    @picture.setter
    def picture(self,image):
        self._picture=image
        self._frames.append(image)
    def next_frame(self):
        # Absorb timer jitter without accumulating an unbounded video delay.
        try: return self._frames.popleft()
        except IndexError: return self._picture
    def say(self,text,voice='HoaiMy'):
        self.voice_id+=1
        key=self.voice_id
        self.audio=(0,np.array([],dtype='<i2'))
        self.voice_pending=key if text else None
        if not text: return
        question=self.reading_question
        text,request=prepare(text,voice,True) if question else prepare(text,voice)
        def job():
            try:
                if question and request:
                    try:
                        sound=request.result(timeout=self.question_wait)
                    except Exception:
                        if key!=self.voice_id:return
                        if not self.backup:raise
                        sound=speech(text)
                        self.events.put(('backup',key))
                else:sound=request.result(timeout=8) if request else speech(text)
                if key==self.voice_id: self.events.put(('audio',key,sound))
            except Exception as exc:
                if key==self.voice_id:
                    self.events.put(('voice_error',key))
                    _log.warning('Playback %s %s %s',voice,'question' if question else 'other',type(exc).__name__)
        threading.Thread(target=job,daemon=True).start()

class PacketWriter:
    """Let the encoder keep its clock during short network stalls."""
    def __init__(self,output):
        self.output=output
        self.written=0
        self.pending=queue.Queue(maxsize=120)
        self.error=None
        self.peak=0
        self.worker=threading.Thread(target=self.write)
        self.worker.start()

    def write(self):
        try:
            while True:
                packet=self.pending.get()
                if packet is None: break
                start=time.monotonic()
                size=packet.size
                self.output.mux(packet)
                self.written+=size
                self.peak=max(self.peak,time.monotonic()-start)
        except Exception as e:
            self.error=e

    def send(self,packet):
        while self.error is None:
            try:
                self.pending.put(packet,timeout=.1)
                return
            except queue.Full: pass
        raise self.error

    def finish(self):
        if self.worker.is_alive(): self.send(None)
        self.worker.join()
        if self.error is not None: raise self.error

_RETRY=(1,2,4,8,15)

def stream_logger():
    import logging
    from logging.handlers import RotatingFileHandler
    log=logging.getLogger('quiz.stream')
    log.propagate=False
    if not log.handlers:
        handler=RotatingFileHandler(BASE/'stream.log',maxBytes=2000000,backupCount=3,
                                    encoding='utf8',delay=True)
        handler.setFormatter(logging.Formatter('%(asctime)s %(process)d %(message)s'))
        log.addHandler(handler)
        log.setLevel(logging.INFO)
    return log

def _monitor(feed,writer,stop,finished,log):
    previous=0
    last=progress=time.monotonic()
    stalled=False
    while not finished.wait(2) and not stop.is_set():
        now=time.monotonic()
        total=writer.written
        rate=(total-previous)*8/1000/(now-last)
        if total>previous:
            progress=now
            feed.events.put(('healthy',f'Đang gửi  ·  {rate:.0f} kb/s  ·  Hàng đợi {writer.pending.qsize()}/120'))
            stalled=False
        elif now-progress>=4 and not stalled:
            stalled=True
            feed.events.put(('outage','Luồng bị nghẽn · 0 kb/s · Đang chờ kết nối'))
        log.info('sent_kbps=%.1f queue=%d stalled_s=%.1f',rate,writer.pending.qsize(),now-progress)
        previous,last=total,now

def encode(feed,target,stop,live=False):
    if not live:
        try:
            _encode_once(feed,target,stop,False,None)
            feed.events.put(('done','Đã lưu '+Path(target).name))
        except Exception as exc:
            feed.events.put(('done','Không thể ghi MP4 · '+type(exc).__name__))
        return
    log=stream_logger()
    failures=0
    log.info('start mode=%s profile=%s fps=30','rtmp' if str(target).startswith(('rtmp://','rtmps://')) else 'file',getattr(feed,'profile','hd'))
    while not stop.is_set():
        started=time.monotonic()
        try:
            _encode_once(feed,target,stop,True,log)
            if stop.is_set():break
            raise ConnectionError()
        except Exception as exc:
            elapsed=time.monotonic()-started
            # Exception text and URLs can contain the stream key.
            error=type(exc).__name__
            log.info('failure=%s errno=%s elapsed=%.2f stopping=%s',error,getattr(exc,'errno',None),elapsed,stop.is_set())
            if stop.is_set():break
            if elapsed>=60:failures=0
            if failures>=len(_RETRY):
                log.info('retries exhausted')
                feed.events.put(('failed','Mất luồng · '+error+' · Kiểm tra YouTube Studio'))
                return
            delay=_RETRY[failures]
            failures+=1
            log.info('retry=%d delay=%ds',failures,delay)
            feed.events.put(('outage',f'Mất luồng · {error} · Thử lại {failures}/{len(_RETRY)} sau {delay}s'))
            if stop.wait(delay):break
    log.info('stopped by request')
    feed.events.put(('done','Đã dừng phát'))

def _encode_once(feed,target,stop,live,log):
    finished=threading.Event()
    monitor=None
    output=None
    writer=None
    try:
        options={'flvflags':'no_duration_filesize'} if live else {}
        if live and str(target).startswith(('rtmp://','rtmps://')):
            options['rw_timeout']='8000000'
        output=av.open(target,'w',format='flv' if live else 'mp4',timeout=(10,8) if live else None,
                       options=options)
        v=output.add_stream('libx264', rate=30)
        _,width,height,rate,peak=PROFILES[getattr(feed,'profile','hd')] if live else ('mp4',1080,1920,5500,6000)
        v.width,v.height,v.pix_fmt=width,height,'yuv420p'
        v.bit_rate=rate*1000
        v.options={'preset':'veryfast','tune':'zerolatency','g':'60','sc_threshold':'0','maxrate':f'{peak}k','bufsize':f'{peak*3//2}k' if live else '12000k','threads':'4'}
        a=output.add_stream('aac',rate=48000)
        a.layout='mono'
        a.bit_rate=128000
        output.start_encoding()
        if live:
            writer=PacketWriter(output)
            log.info('encoder opened %dx%d video=%dk peak=%dk audio=128k',width,height,rate,peak)
            monitor=threading.Thread(target=_monitor,args=(feed,writer,stop,finished,log),daemon=True)
            monitor.start()
        mux=writer.send if writer else output.mux
        feed.events.put(('output','Đang kiểm tra luồng gửi' if live else 'Đang ghi MP4'))
        origin=time.monotonic()
        n=0
        audio_index=0
        skipped=0
        repeated=0
        peak_write=0
        peak_encode=0
        report_at=origin+15
        last_report=-10
        previous=None
        while not stop.is_set():
            deadline=origin+n/30
            if stop.wait(max(0,deadline-time.monotonic())): break
            lag=time.monotonic()-deadline
            if live and lag>.1:
                missed=int(lag*30)
                n+=missed
                skipped+=missed
                if n/30-last_report>=10:
                    log.info('late_frames=%d',skipped)
                    last_report=n/30
            begin_encode=time.monotonic()
            im=feed.next_frame()
            if im is previous: repeated+=1
            if im is not previous:
                rgb=np.frombuffer(im.constBits(),dtype=np.uint8).reshape(im.height(),im.width(),4)
                yuv=av.VideoFrame.from_ndarray(rgb,format='bgra').reformat(width=width,height=height,format='yuv420p')
                previous=im
            yuv.pts=n
            yuv.time_base=Fraction(1,30)
            packets=v.encode(yuv)
            begin_write=time.monotonic()
            peak_encode=max(peak_encode,begin_write-begin_encode)
            for packet in packets: mux(packet)
            while audio_index<=n:
                pcm=feed.mix(origin,audio_index*1600,1600).reshape(1,-1)
                frame=av.AudioFrame.from_ndarray(pcm,format='s16',layout='mono')
                frame.pts=audio_index*1600
                frame.sample_rate=48000
                frame.time_base=Fraction(1,48000)
                for packet in a.encode(frame): mux(packet)
                audio_index+=1
            peak_write=max(peak_write,time.monotonic()-begin_write)
            n+=1
            if live and time.monotonic()>=report_at:
                log.info(f'{n/30:.1f}s total={n} skipped={skipped} repeated={repeated} window_peak_encode={peak_encode:.3f}s peak_queue_audio={peak_write:.3f}s peak_mux={writer.peak:.3f}s')
                report_at+=15
                peak_encode=peak_write=0
        if live: log.info(f'Final total={n} skipped={skipped} repeated={repeated}')
        for stream in (v,a):
            for packet in stream.encode(): mux(packet)
        if writer: writer.finish()
        output.close()
        output=None
    except Exception:
        if writer and writer.worker.is_alive():
            try: writer.finish()
            except Exception: pass
        if output:
            try: output.close()
            except Exception: pass
        raise
    finally:
        finished.set()
        if monitor and monitor.ident is not None:monitor.join()

class GoogleReader:
    def __init__(self):
        self.lock=threading.Lock()
        self.creds=None

    def login(self):
        import os
        from google_auth_oauthlib.flow import InstalledAppFlow
        client=Path(os.environ['LOCALAPPDATA'])/'VienBiYouTube'/'client_secret.json'
        if not client.is_file(): raise ValueError('Không tìm thấy cấu hình OAuth của Music')
        flow=InstalledAppFlow.from_client_secrets_file(str(client),
            ['https://www.googleapis.com/auth/youtube.readonly'])
        self.creds=flow.run_local_server(host='127.0.0.1',port=0,timeout_seconds=180,
            authorization_prompt_message=None,success_message='QuizStudio connected. Return to the app.',
            prompt='select_account', access_type='offline')

    def headers(self):
        from google.auth.transport.requests import Request
        with self.lock:
            headers={}
            self.creds.before_request(Request(),'GET','https://www.googleapis.com/youtube/v3/',headers)
            return headers

def auth_headers(key):
    return {'X-Goog-Api-Key':key} if isinstance(key,str) else key.headers()

def lookup(ids,key,stop,events):
    try:
        r=requests.get('https://www.googleapis.com/youtube/v3/channels',
            params={'part':'snippet','id':','.join(ids),'maxResults':50,'fields':'items(id,snippet/customUrl)'},
            headers=auth_headers(key),timeout=(3,6))
        r.raise_for_status()
        result={}
        for row in r.json().get('items',[]):
            value=row.get('snippet',{}).get('customUrl','')
            if row.get('id') in ids and value.startswith('@') and len(value)>1 and not any(c.isspace() for c in value):
                result[row['id']]=value
        if not stop.is_set(): events.put(('handles',stop,result))
    except (requests.RequestException,ValueError,KeyError):
        pass

def chat(video,key,stop,events):
    def get(route,**params):
        r=session.get('https://www.googleapis.com/youtube/v3/'+route,params=params,headers=auth_headers(key),timeout=(4,10))
        if not r.ok:
            reason=r.json().get('error',{}).get('errors',[{}])[0].get('reason','')
            raise ValueError('YouTube API '+str(r.status_code)+' '+str(reason)[:40])
        return r.json()
    try:
        if isinstance(key,GoogleReader) and key.creds is None:
            try: key.login()
            except Exception:
                events.put(('chatend','Đăng nhập không thành công hoặc hết thời gian. Thử lại.'))
                return
        if stop.is_set():
            events.put(('chatend','Đã ngắt chat'))
            return
        with requests.Session() as session:
            if video:
                videos=get('videos',part='liveStreamingDetails',id=video)['items']
                cid=videos[0].get('liveStreamingDetails',{}).get('activeLiveChatId') if videos else None
            else:
                videos=get('liveBroadcasts',part='snippet',broadcastStatus='active',broadcastType='all')['items']
                if not videos: raise ValueError('Đã đăng nhập · Kênh chưa live. Dán link live để thử.')
                if len(videos)>1: raise ValueError('Có nhiều live · Hãy dán link cần đọc')
                cid=videos[0]['snippet'].get('liveChatId')
            if not cid: raise ValueError('Chưa có chat đang hoạt động')
            page=''
            first=True
            seen=set()
            queried=set()
            pending=set()
            worker=None
            while not stop.is_set():
                for attempt in range(4):
                    try:
                        data=get('liveChat/messages',liveChatId=cid,part='snippet,authorDetails',**({'pageToken':page} if page else {}))
                        break
                    except (requests.RequestException,ValueError) as err:
                        detail=str(err)[:80] if type(err)==ValueError and str(err).startswith('YouTube API ') else type(err).__name__
                        print('Chat poll:',detail,flush=True)
                        if attempt==3 or 'quotaExceeded' in detail or 'dailyLimitExceeded' in detail: raise
                        if stop.wait(4*2**attempt): break
                if stop.is_set(): break
                batch=[]
                for item in data.get('items',[]):
                    snippet=item['snippet']
                    if item['id'] in seen or snippet['type']!='textMessageEvent': continue
                    seen.add(item['id'])
                    stamp=datetime.datetime.fromisoformat(snippet['publishedAt']).timestamp()
                    who=item['authorDetails']
                    batch.append((stamp,who['channelId'],who['displayName'],snippet['textMessageDetails']['messageText']))
                if first: events.put(('chat','Đã kết nối chat YouTube'))
                batch.sort(key=lambda t:t[0])
                if first: batch=batch[-20:]
                for stamp,uid,name,body in batch:
                    events.put(('history' if first else 'answer',uid,name,body,stamp))
                events.put(('poll',time.time()))
                pending.update(uid for _,uid,name,_ in batch if uid not in queried and not name.startswith('@'))
                if pending and (worker is None or not worker.is_alive()):
                    ids=list(pending)[:50]
                    pending.difference_update(ids)
                    queried.update(ids)
                    worker=threading.Thread(target=lookup,args=(ids,key,stop,events),daemon=True)
                    worker.start()
                first=False
                if len(seen)>20000: seen={i['id'] for i in data.get('items',[])}
                page=data.get('nextPageToken')
                if not page or data.get('offlineAt'): break
                stop.wait(max(1,data.get('pollingIntervalMillis',5000)/1000))
    except ValueError as e: events.put(('chatend',str(e)[:90] if type(e)==ValueError else 'Phản hồi API không hợp lệ'))
    except Exception as e: events.put(('chatend','Mất kết nối · '+type(e).__name__))
    else: events.put(('chatend','Đã ngắt chat'))
