import asyncio,io,re,sys,threading,unicodedata
from concurrent.futures import Future
from collections import OrderedDict
import hashlib,os,time,logging
import av,numpy as np
from game import BASE

if (BASE/'vendor').is_dir():
    sys.path.insert(0,str(BASE/'vendor'))

def spoken_name(name):
    name=unicodedata.normalize('NFC',name)
    name=re.sub(r'(?<=[a-zà-ỹ])(?=[A-ZĐ])',' ',name)
    return ' '.join(re.findall(r'[^\W_]+',name))[:35].strip() or 'người chơi ẩn danh'

def podium(game):
    return '. '.join(rank+' '+spoken_name(game.people[uid][0])
        for rank,uid in zip(('Xin chúc mừng người về nhất,','Hạng nhì,','Hạng ba,'),game.finishers))

def decode(data):
    r=av.AudioResampler(format='s16',layout='mono',rate=48000)
    with av.open(io.BytesIO(data),format='mp3') as src:
        chunks=[o.to_ndarray().ravel() for frame in src.decode(audio=0) for o in r.resample(frame)]
        chunks.extend(o.to_ndarray().ravel() for o in r.resample(None))
    return np.concatenate(chunks)

async def download(text,voice):
    import edge_tts
    reader=edge_tts.Communicate(text,'vi-VN-'+voice+'Neural',rate='+0%',connect_timeout=7,receive_timeout=12)
    data=bytearray()
    async for chunk in reader.stream():
        if chunk['type']=='audio': data.extend(chunk['data'])
    return decode(data)

slots=threading.BoundedSemaphore(3)
_cache=OrderedDict()
_lock=threading.RLock()
_folder=BASE/'voice_cache'
_log=logging.getLogger('quiz.voice')
_log.setLevel(logging.WARNING)
if not _log.handlers:
    handler=logging.FileHandler(BASE/'voice-errors.log',encoding='utf8',delay=True)
    handler.setFormatter(logging.Formatter('%(asctime)s %(message)s'))
    _log.addHandler(handler)

def clip(text,voice,store=False):
    key=(text,voice)
    with _lock:
        old=_cache.get(key)
        if old is not None and not (old.done() and old.exception() is not None):
            _cache.move_to_end(key)
            return old
        result=Future()
        _cache[key]=result
        for k in list(_cache):
            if len(_cache)<=24: break
            if _cache[k].done(): del _cache[k]
    def work():
        path=audio_path(text,voice)
        try:
            if store and path.exists():
                try:
                    audio=np.fromfile(path,dtype='<i2')
                    if audio.size>0 and np.any(audio):
                        result.set_result(audio)
                        return
                except OSError: pass
            if text=='Chào mừng đến với Đấu trường Tri thức! Các bạn đã sẵn sàng chưa?' and voice in ('HoaiMy','NamMinh'):
                greeting=BASE/(voice+'.mp3')
                if greeting.exists():
                    result.set_result(decode(greeting.read_bytes()))
                    return
            for attempt in range(2):
                try:
                    with slots:
                        audio=asyncio.run(asyncio.wait_for(download(text,voice),17))
                    if not audio.size or not np.any(audio):raise ValueError('Empty audio')
                    break
                except Exception:
                    if attempt:raise
                    time.sleep(.3)
            if store:
                try:
                    _folder.mkdir(exist_ok=True)
                    tmp=path.with_suffix(f'.{os.getpid()}.tmp')
                    audio.astype('<i2',copy=False).tofile(tmp)
                    tmp.replace(path)
                except OSError: pass
            result.set_result(audio)
        except Exception as exc:
            result.set_exception(exc)
            _log.warning('TTS %s %s %s',voice,'bank' if store else 'other',type(exc).__name__)
    threading.Thread(target=work,daemon=True).start()
    return result

def clean_text(text):
    return text.replace('×',' nhân ').replace('−',' trừ ').replace('= ?',' bằng bao nhiêu?')

def audio_path(text,voice):
    return _folder/(hashlib.sha256(('v1'+voice+text).encode()).hexdigest()+'.pcm')

def prepare(text,voice,store=False):
    text=clean_text(text)
    return text,clip(text,voice,store) if voice!='An' else None

def ready(text,voice):
    text=clean_text(text)
    with _lock:
        future=_cache.get((text,voice))
        if future is not None and future.done() and future.exception() is None:return True
    return audio_path(text,voice).is_file()

INTRO='Mình cùng khởi động nhé! '
def choose_question(deck,voice,first):
    if voice=='An' or not deck:return
    if first and ready(INTRO+narration(deck[-1]),voice):return
    for idx in range(len(deck)-1,max(-1,len(deck)-13),-1):
        if ready(narration(deck[idx]),voice):
            # Keep a delayed question at the front of the queue.
            deck.append(deck.pop(idx))
            return

_warm_lock=threading.Lock()
def warm_questions(deck,voice):
    if voice=='An' or not deck:return
    lines=list(dict.fromkeys(narration(q) for q in reversed(deck[-12:])))
    def warm():
        if not _warm_lock.acquire(blocking=False):return
        try:
            for line in lines:
                if ready(line,voice):continue
                try:prepare(line,voice,True)[1].result(timeout=45)
                except Exception:pass
        finally:_warm_lock.release()
    threading.Thread(target=warm,daemon=True).start()

def narration(q):
    category,prompt,_=q
    if category=='Điền chữ':
        return prompt.split(':')[0]+'. Bạn điền chữ còn thiếu nhé!'
    if category=='Ô chữ':
        if ':' not in prompt: return prompt.split('.')[0]+'.'
        return prompt.split(':')[0]+'. Các chữ cái có trên màn hình nhé!'
    if category=='Giải mã':
        return 'Nhìn các chữ cái đầu trên màn hình, bạn đoán ra câu nào?'
    if category=='Đảo từ':
        return 'Hãy sắp xếp các từ trên màn hình thành một câu quen thuộc.'
    if category=='Tục ngữ' and prompt.startswith('Điền'):
        return prompt.replace('…',' chỗ trống ').replace('“','').replace('”','')
    if category=='Tục ngữ' and prompt.endswith('…'):
        return 'Điền vào chỗ trống nhé! '+prompt[:-1].strip()+'?'
    if category=='Tục ngữ':
        return 'Bạn điền gì vào đầu câu tục ngữ này? '+prompt.split(':')[-1].strip(' “…”.')+'?'
    return prompt.replace('…',', chỗ trống, ').replace('“','').replace('”','')

def number_line(number):
    units='không một hai ba bốn năm sáu bảy tám chín'.split()
    if number==20:return 'Câu hai mươi, nhân đôi điểm!'
    if number==10:return 'Câu mười.'
    return 'Câu '+('mười ' if number>10 else '')+('lăm' if number==15 else units[number%10])+'.'
