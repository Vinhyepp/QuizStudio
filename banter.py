import random,threading,wave,hashlib
import numpy as np
from mc_voice import clip,BASE

LINES={
'lobby':[
'Bạn nào vừa vào, chào mình một tiếng xem nào!',
'Chọn một cái bục trong đầu đi. Biết đâu lát nữa lại đứng chính giữa!',
'Cứ gõ đáp án vào phần bình luận nhé. Không dấu cũng được!',
'Mỗi câu có ba lượt đoán. Sai lần đầu thì mình thử lại!',
'Khởi động ngón tay cái nào. Sắp thi gõ nhanh rồi đây!',
'Đố bạn hôm nay ai sẽ là người đầu tiên lấy mười điểm?'],
'quiet':[
'Ủa, mọi người đang nghĩ hay đang chờ nhau gõ trước đấy?',
'Ai mở hàng câu này nào?',
'Có khi đáp án đầu tiên bạn nghĩ tới lại đúng đấy!',
'Đọc lại một lượt xem. Có chữ nào làm bạn đổi ý không?',
'Mình cho bạn ba lượt mà. Cứ thử một đáp án xem sao!',
'Bạn nào đang xem mà chưa chơi, thử sức câu này nhé!',
'Bàn phím sẵn sàng chưa? Mình chờ đáp án đầu tiên đây!',
'Câu này mà chơi cùng bạn thân, bạn có dám cá mình nhanh hơn không?'],
'trying':[
'Vẫn chưa trúng rồi. Thử nghĩ theo hướng khác xem sao!',
'Mình chưa thấy đáp án đúng. Ai còn lượt thì thử tiếp nhé!',
'Chà, câu này đang làm khó cả sân khấu rồi!',
'Đừng vội bỏ cuộc nhé. Vẫn còn cơ hội lấy mười điểm!',
'Đọc kỹ đề một lần nữa nào. Mình vẫn đang chờ người về nhất!',
'Ai sẽ phá được thế bí này đây?'],
'winning':[
'Có người tìm ra rồi! Mình giữ bí mật thêm chút nữa nhé.',
'Đã có đáp án đúng. Còn bạn, bạn chốt gì nào?',
'Nhanh tay thật đấy! Để xem lần này ai đứng nhất nhé.',
'Có người ghi điểm rồi kìa. Vẫn còn thời gian cho bạn đấy!',
'Chà, có người bắt đúng ý câu hỏi rồi!',
'Bạn nào vừa trả lời đúng thì lát nữa nhớ tìm tên mình trên bảng nhé!',
'Có điểm rồi nha! Đố bạn đoán được ai đang dẫn đầu câu này?',
'Mình đã thấy đáp án đúng. Ai còn đang phân vân thì chốt thôi!'],
'general':[
'Bạn nghĩ câu này dễ hay khó? Lát nữa bật mí cho mình biết nhé!',
'Đừng quên, gõ không dấu vẫn được tính điểm nha!',
'Có ai vừa gõ xong lại xóa đi không đấy?',
'Bạn đã chốt đáp án cuối cùng của mình chưa?',
'Người mới vào vẫn kịp chơi câu này nhé!',
'Đoán thầm trong đầu thì mình không cộng điểm được đâu nha!',
'Chơi một mình hay đang có người ngồi cạnh mách nước đấy?',
'Bạn thử đoán xem có bao nhiêu người sẽ trả lời đúng câu này?']}
def path_for(line,voice):
    return BASE/'banter_audio'/(voice+'-'+hashlib.sha256(line.encode()).hexdigest()[:16]+'.wav')

def render(line,voice):
    path=path_for(line,voice)
    if path.exists():
        with wave.open(str(path),'rb') as src:
            return np.frombuffer(src.readframes(src.getnframes()),dtype='<i2')
    if voice=='An':
        from media import speech
        return speech(line)
    data=clip(line,voice).result(55)
    path.parent.mkdir(exist_ok=True)
    with wave.open(str(path),'wb') as out:
        out.setparams((1,2,48000,0,'NONE','NONE'))
        out.writeframes(data.tobytes())
    return data

if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    def make(s):
        try: print(path_for(s,'HoaiMy').name,len(render(s,'HoaiMy')),flush=True)
        except Exception as e: print(type(e).__name__,flush=True)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(make,[lines[i] for i in range(2) for lines in LINES.values()]))

class Banter:
    def __init__(self):
        self.ready={}
        self.pending=False
        self.recent=[]
        self.slots=[]
        self.voice=None
        self.last=-100
    def begin(self,voice,lobby=False):
        self.voice=voice
        if voice: self.recent.append(None)
        self.recent=self.recent[-6:]
        self.slots=[12,30] if lobby else [14,27]
        if not lobby and random.random()<.65: self.slots.pop()
        if not voice or self.pending:return
        self.pending=True
        def worker():
            try:
                groups=['lobby','general','quiet','winning','trying'] if lobby else ['general','winning','quiet','trying','lobby']
                groups+=['near','retry']
                missing=[]
                for group in groups:
                    lines=LINES[group].copy()
                    random.shuffle(lines)
                    for line in lines:
                        key=(voice,line)
                        if key in self.ready: continue
                        if voice=='An' or path_for(line,voice).exists():
                            try: self.ready[key]=render(line,voice)
                            except Exception: pass
                        else: missing.append((group,line))
                # One background request at a time leaves room for questions and answers.
                for group in groups:
                    if self.voice!=voice: break
                    line=next((s for k,s in missing if k==group),None)
                    if line:
                        try: self.ready[voice,line]=render(line,voice)
                        except Exception: pass
            finally: self.pending=False
        threading.Thread(target=worker,daemon=True).start()
    def take(self,g,now,busy):
        if not self.slots or not self.voice: return
        if g.phase=='open':
            elapsed=now-g.begin
            left=g.end-now-10
            retry=any(uid not in g.wins and n<3 for uid,n in g.attempts.items())
            group='near' if g.near else 'retry' if retry and g.wins else 'winning' if g.wins else 'trying' if g.sent else 'quiet'
        elif g.phase=='idle' and getattr(g,'lobby_until',None):
            elapsed=45+now-g.lobby_until
            left=g.lobby_until-now-4
            group='lobby'
        else: return
        if elapsed<self.slots[0]:return
        if elapsed>self.slots[0]+4 or left<=0:
            self.slots.pop(0)
            return
        if now<max(busy+2,self.last+10):return
        for category in ([group] if group=='lobby' else [group,'general']):
            options=[]
            for line in LINES[category]:
                if getattr(g,'number',0)==20 and 'mười điểm' in line:continue
                data=self.ready.get((self.voice,line))
                if data is not None and line not in self.recent and 0<len(data)/48000<left-.25:
                    options.append((line,data))
            if options:
                line,data=random.choice(options)
                self.recent=(self.recent+[line])[-6:]
                self.slots.pop(0)
                self.last=now
                return data

REACTIONS={
'empty':[
'Ơ, cả nhà đang nhường nhau à? Câu sau mình cần một bạn mở hàng nhé!',
'Có ai vừa nghĩ đúng mà chưa kịp gõ không? Câu tới cứ mạnh dạn nha!',
'Câu vừa rồi chưa ai lên tiếng. Bạn đang xem thử vào chơi với mình một câu nhé!',
'Đoán trong đầu thì mình đâu có biết! Câu sau nhớ gõ cho mình xem với nha!',
'Mười điểm vẫn chưa có chủ. Câu tiếp theo, ai xung phong nào?',
'Cả nhà im ắng thế! Mình hẹn nhau ở câu sau nhé. Gõ không dấu cũng được mà!'],
'missed':[
'Ôi, câu này chưa ai trúng rồi! Cảm ơn các bạn đã thử nhé. Mình gỡ lại câu sau!',
'Đề này làm khó cả nhà rồi. Thôi, mình làm lại từ đầu ở câu tiếp theo nha!',
'Có người dám đoán là vui rồi! Câu sau mỗi bạn lại có đủ ba lượt nhé!',
'Chưa có ai lấy được mười điểm. Giờ biết đáp án rồi, có ai vừa à lên không?',
'Tiếc quá, chưa có đáp án nào khớp cả. Câu tới mình cùng gỡ điểm nào!',
'Cảm ơn cả nhà đã đoán cùng mình. Câu này hơi hóc búa nhỉ? Thử tiếp nhé!'],
'first':[
'{name} ơi, bạn về nhất câu này rồi! Quá xuất sắc, mười điểm!',
'Vừa nhanh vừa chuẩn! Chúc mừng {name} đã về nhất và giành mười điểm!',
'Vỗ tay cho {name} nào! Bạn trả lời đúng nhanh nhất, trọn mười điểm!',
'Người về nhất là {name}! Chốt đáp án quá chuẩn, mười điểm cho bạn!',
'Mười điểm cho người về nhất, {name}! Giỏi lắm!',
'Chúc mừng {name}! Nhanh nhất câu này, bạn mang về trọn mười điểm!'],
'only':[
'{name} ơi, chỉ mình bạn giải được thôi! Về nhất với mười điểm, quá đỉnh!',
'Một mình {name} trả lời đúng và về nhất! Xuất sắc, mười điểm cho bạn!',
'Chúc mừng {name}! Bạn là người duy nhất trả lời đúng, về nhất với mười điểm!']}

REACTIONS['first'] += [
'Đáp án vừa hiện ra là mình phải gọi tên {name} rồi. Bạn về nhất, mười điểm!',
'Ai đang chờ nghe tên mình nào? Người về nhất là {name}, mười điểm rất xứng đáng!',
'Mười điểm đã có chủ! {name} trả lời đúng nhanh nhất. Khéo quá!',
'{name} này, bạn có bí quyết gì thế? Về nhất rồi đấy, mười điểm nhé!',
'Cả nhà thả một tràng pháo tay cho {name} nào. Về nhất, trọn mười điểm!',
'Nhanh tay mà vẫn chuẩn. {name} về nhất, nhận mười điểm!',
'{name} đã giành được mười điểm đầu bảng câu này! Chúc mừng bạn về nhất!',
'Đố cả nhà ai về nhất? Chính là {name}! Mười điểm cho pha trả lời quá nhanh!',
'Có bạn vừa bỏ túi mười điểm. {name} ơi, bạn nhanh nhất câu này rồi!',
'Về nhất câu này là {name}. Thử giữ phong độ nhé, mười điểm cho bạn!',
'Xem ai vừa lấy mười điểm này! Xin chúc mừng {name} về nhất!',
'{name} ơi, nghe rõ không nào? Bạn về nhất rồi đấy! Mười điểm, hay lắm!',
'Đúng ý rồi! {name} là người đầu tiên tìm ra đáp án. Mười điểm cho bạn nhé!',
'Mình xin dành mười điểm cho {name}. Bạn đã về nhất câu này, rất đáng khen!'
]
REACTIONS['near']=[
'Có bạn chỉ lệch một chữ thôi. Tiếc thật! Câu tới mình thử lại nhé.',
'Có đáp án gần khớp rồi đấy! Nhớ nhìn lại chữ vừa gõ trước khi gửi nha.',
'Suýt trúng rồi! Chỉ khác một chút ở cách viết. Câu sau mình gỡ nhé!',
'Đã có bạn đoán sát lắm rồi. Đừng nản, mình cùng thử tiếp nào!'
]
REACTIONS['support']=[
'Bạn nào chưa trúng thì mình gỡ ở câu sau nhé!',
'Đoán sai cũng không bị trừ điểm đâu, cứ mạnh dạn nhé!',
'Chưa tới lượt mình nghe tên à? Câu sau mình thử tiếp nhé!',
'Cảm ơn cả những bạn chưa đoán trúng. Có các bạn chơi cùng mới vui!'
]
LINES['near']=[
'Có bạn gõ gần khớp rồi đấy. Nếu còn lượt, kiểm tra lại từng chữ nhé!',
'Suýt nữa thì trúng! Bạn nào còn lượt thử nhìn lại cách viết xem sao.']
LINES['retry']=[
'Có bạn đã thử rồi. Ai còn lượt có thể sửa đáp án ngay nhé!',
'Đừng lo nếu vừa gõ sai. Mỗi câu mình có ba lượt mà!']

def pick(group,previous):
    # Cycle through shuffled lines without repeating at the boundary.
    pool=list(previous.get(group+'_pool',()))
    if not pool:
        pool=REACTIONS[group].copy()
        random.shuffle(pool)
        if len(pool)>1 and pool[-1]==previous.get(group):pool.reverse()
    line=pool.pop()
    previous[group+'_pool']=tuple(pool)
    previous[group]=line
    return line

def reaction(game,mode,previous):
    from mc_voice import spoken_name
    ids=game.finishers
    if not ids:
        line=pick('near' if game.near else 'missed' if game.sent else 'empty',previous)
        return line.replace('mười điểm','hai mươi điểm') if game.number==20 else line
    if mode=='off':
        text=f'Có {len(ids)} bạn trả lời đúng! Giỏi quá, chúc mừng các bạn nhé!'
    else:
        names=[spoken_name(game.people[k][0]) for k in ids[:3]]
        group='only' if len(ids)==1 and len(game.sent)>1 and game.rounds%3==0 else 'first'
        text=pick(group,previous).format(name=names[0])
        if mode!='first' and len(ids)==2:
            text+=f' {names[1]} cũng đúng rồi, bảy điểm nhé!'
        elif mode!='first' and len(ids)>=3:
            text+=f' Về nhì là {names[1]}, về ba là {names[2]}.'
            if len(ids)>3: text+=f' Tổng cộng có {len(ids)} bạn trả lời đúng!'
    if game.near: text+=' '+pick('near',previous)
    elif len(game.sent)>len(ids):text+=' '+pick('support',previous)
    elif game.rounds%20==19:
        text+=' Còn đúng một câu nữa là chốt mùa. Ai sẽ bứt lên đây?'
    elif game.rounds%20==1 and len(ids)>1:
        text+=' Mở màn mùa mới mà đã đông vui thế này rồi!'
    elif game.rounds%20==10:
        text+=' Nửa mùa rồi, bạn đang đứng thứ mấy trên bảng?'

    return text.replace("mười điểm","hai mươi điểm").replace("bảy điểm","mười bốn điểm") if game.number==20 else text
