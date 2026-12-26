from prompt_layout import draw_prompt
import time,math,zlib
from PySide6.QtGui import QFont,QFontMetricsF
from cartoons import *
from accessories import bubble,shop,accessory,ITEMS

@lru_cache(80)
def font(size):
    f=QFont('Segoe UI')
    f.setPixelSize(size);f.setWeight(QFont.Black)
    return f

def text(p,x,y,w,h,value,size,color):
    f=font(size); fm=QFontMetricsF(f)
    p.setFont(f);p.setPen(col(color))
    p.drawText(QRectF(x,y,w,h),Qt.AlignCenter,fm.elidedText(str(value),Qt.ElideRight,w))

def decor():
    im=QImage(1080,1920,QImage.Format_RGB32)
    p=QPainter(im);p.setRenderHint(QPainter.Antialiasing)
    grad(p,0,0,1080,1250,'#151637','#363383')
    for d in (1,-1):
        p.save()
        if d<0: p.translate(1080,0);p.scale(-1,1)
        for k in range(4):
            x=22+k*64
            path(p,'#34338c',[(x,0),(x+28,0),(x-50,140),(x-80,140)],None)
        for j in range(14):
            y=175+j*73
            box(p,0,y,32,52,7,'#5940a0')
            box(p,0,y+4,19,5,2,'#ae87ed')
        p.restore()
    grad(p,0,1130,1080,790,'#302366','#0e112f')
    for i in range(-7,8):
        line(p,540+i*66,1160,540+i*230,1920,'#252883',2)
    for y in (1270,1370,1510,1720):
        line(p,0,y,1080,y,'#252775',2)
    grad(p,0,1220,1080,700,'#150e1430','#ec0e112b')
    for j in range(3):
        y=864+212*j
        box(p,8,y,1064,84,37,'#161433',INK,4)
        box(p,8,y,1064,60,29,'#5543a9',INK,4)
        box(p,18,y+39,1044,11,5,'#9471ff')
        box(p,30,y+41,1020,4,2,'#eed2ff')
    box(p,14,164,1052,462,36,'#0d112b',INK,6)
    box(p,14,145,1052,463,36,'#3570ca',INK,6)
    box(p,24,150,1032,437,30,'#57dadf',INK,4)
    box(p,36,162,1008,412,24,'#fffae5',INK,4)
    for x in (55,1025):
        for y in (182,554): oval(p,x,y,5,5,'#edae60')
    box(p,65,1352,950,103,36,'#141634','#7461d5',3)
    text(p,70,1351,940,60,'ĐẤU TRƯỜNG TRI THỨC',41,'#ffe274')
    for x in (201,879):star(p,x,1383,13,'#69eee1')
    p.end()
    return im

GUIDES=(
    (('điểm danh','Nhận 20 xu mỗi ngày'),('xu','Xem số dư'),('kho đồ','Xem ảnh và mã đồ')),
    (('shop 15','Xem giá món 15'),('mua 15','Mua và đeo ngay'),('mặc 15','Đổi món đã có')),
    (('nam / nữ','Chọn nhân vật'),('tóc 3','Chọn tóc từ 1 đến 8'),('da 2','Chọn da từ 1 đến 6')),
    (('tháo 15','Cất riêng món 15'),('tháo','Cất mọi phụ kiện'),('reset','Đặt lại ngoại hình')),
)

@lru_cache(20)
def footer_page(page):
    im=QImage(1080,438,QImage.Format_ARGB32_Premultiplied)
    im.fill(0)
    p=QPainter(im)
    p.setRenderHint(QPainter.Antialiasing)
    try:
        text(p,70,0,940,42,'TỦ ĐỒ     •     '+str(page+1)+' / 20',27,'#e8dcff')
        for i in range(3):
            code=3*page+i+1
            name,price,_=ITEMS[code]
            x=60+i*324
            box(p,x,48,312,186,23,'#24204a','#4d4685',2)
            box(p,x+12,58,64,36,13,'#433c76')
            text(p,x+12,57,64,36,f'{code:02}',23,'#dedbff')
            text(p,x+7,137,298,42,f'{name} · {price} xu',26,'#ffe290')
            box(p,x+68,180,176,42,19,'#184655')
            text(p,x+68,178,176,43,f'mua {code:02}',29,'#9affea')
        text(p,60,242,960,44,'GÕ VÀO CHAT    •    CÓ THỂ VIẾT KHÔNG DẤU',24,'#a7a4dd')
        for j,(cmd,hint) in enumerate(GUIDES[page%len(GUIDES)]):
            sample=f'{page*3+1:02}'
            cmd=cmd.replace('15',sample)
            hint=hint.replace('15',sample)
            y=294+45*j
            box(p,112,y,258,39,13,'#322960')
            text(p,112,y-2,258,41,cmd,26,'#8cf5df')
            p.setFont(font(26));p.setPen(col('#dfdef5'))
            p.drawText(QRectF(401,y-2,600,41),Qt.AlignVCenter|Qt.AlignLeft,hint)
    finally:p.end()
    return im

def footer(p,t):
    page=int(t//8)%20
    p.save()
    p.translate(0,1476)
    p.setOpacity(.88*min(1,.35+min(t%8,8-t%8)*3))
    p.drawImage(0,0,footer_page(page))
    for i in range(3):
        code=3*page+i+1
        p.save()
        p.translate(216+324*i,97+3*sin(3*t+i))
        scale=2.2 if code>=55 else 1.6 if 19<=code<=24 else 1.05
        p.scale(scale,scale)
        accessory(p,code,t+i)
        p.restore()
    p.restore()

def inventory_bar(p,g,uid,t):
    store=g.shop
    ids=store.inventory_ids
    first=store.page*6
    visible=ids[first:first+6]
    gear=store.outfits.get(uid,{})
    name=g.people[uid][0]
    key=name.casefold() if g.guests and name.startswith('@') else uid
    actor=(int(key) if key.isdecimal() and len(key)<4 else zlib.crc32(key.encode()))%48
    look=g.looks.get(name.casefold() if name.startswith('@') else uid)
    if look:actor=(actor,*look)
    p.save()
    p.translate(0,1343)
    box(p,22,0,1036,127,25,'#171439','#927bdc',3)
    p.save();p.translate(86,107);p.scale(.72,.72)
    player(p,actor,t,0,0,False,False,gear)
    p.restore()
    size=27
    while size>18 and QFontMetricsF(font(size)).horizontalAdvance(name)>250:size-=1
    text(p,145,7,250,37,name,size,'white')
    pages=max(1,(len(ids)+5)//6)
    text(p,145,43,250,35,f'KHO ĐỒ   {store.page+1}/{pages}',24,'#ffda72')
    text(p,145,81,250,34,'kho đồ → tiếp' if pages>1 else 'mặc + mã số',23,'#8bffe2')
    if not visible:
        text(p,405,13,630,49,'Kho còn trống',30,'#ffdb7b')
        text(p,405,62,630,43,'Gõ điểm danh rồi mua 01 để nhận mũ dâu',25,'white')
    for j,code in enumerate(visible):
        x=408+106*j
        on=code in gear.values()
        box(p,x,9,98,109,15,'#164755' if on else '#302956','#69fce1' if on else '#5a518d',2)
        p.save();p.translate(x+49,46+2*sin(3*t+j))
        k=1.75 if code>=55 else .58 if 13<=code<=18 else .73 if 31<=code<=36 else 1.16 if 19<=code<=24 else .8
        p.scale(k,k);accessory(p,code,t);p.restore()
        text(p,x,77,98,36,('✓ ' if on else '')+f'{code:02}',25,'#91ffe0' if on else '#ffe291')
    p.restore()

class Stage:
    def __init__(self):
        self.art=decor()
        self.small_art=self.art.scaled(720,1280,Qt.IgnoreAspectRatio,Qt.SmoothTransformation)
        self.live_width=1080
        self.event=None
        self.hits={}
        self.podium={}
    def stand(self,name,score,rank,mode,skin=None):
        k=(name,score,min(3,rank),mode,skin)
        if k in self.podium: return self.podium[k]
        if len(self.podium)>250:self.podium.pop(next(iter(self.podium)))
        im=QImage(148,116,QImage.Format_ARGB32_Premultiplied);im.fill(0)
        p=QPainter(im);p.setRenderHint(QPainter.Antialiasing)
        c=['#ffce48','#c8defb','#ff9169','#62dcef'][min(3,rank)]
        if mode=='correct': c='#5ef3b1'
        if mode=='miss': c='#ff8c94'
        if mode=='sent': c='#ffdd75'
        if mode=='sleep': c='#a1b3d9'
        if mode=='empty': c='#777999'
        box(p,12,9,124,102,15,'#222050',INK,4)
        box(p,9,5,130,97,13,c,INK,4)
        box(p,3,3,142,13,6,'#f5f7ff',INK,4)
        if skin:
            from collection import trim
            trim(p,skin)
        box(p,16,53,116,43,9,'#151534')
        if QFontMetricsF(font(20)).horizontalAdvance(name)<=118:
            size=next(n for n in range(26,19,-1) if QFontMetricsF(font(n)).horizontalAdvance(name)<=118)
            text(p,14,14,120,38,name,size,INK)
        text(p,17,51,114,45,score,32 if len(str(score))<6 else 24,c)
        p.end()
        self.podium[k]=im
        return im
    def results(self,p,g,elapsed):
        count=len(g.finishers)
        answer=g.question[2][0]
        if not count or elapsed<g.answer_seconds:
            text(p,98,168,884,54,'ĐÁP ÁN',36,'#5b409e')
            size=76
            while size>28 and QFontMetricsF(font(size)).horizontalAdvance(answer)>870:size-=2
            text(p,94,231,892,105,answer,size,'#116c65')
            text(p,90,365,900,58,f'{count} người trả lời đúng' if count or elapsed<g.grace else 'Chưa có ai trả lời đúng',34,INK)
            return
        def fit(x,y,w,h,name,size,color):
            while size>22 and QFontMetricsF(font(size)).horizontalAdvance(name)>w-6:size-=1
            width=QFontMetricsF(font(size)).horizontalAdvance(name)+6
            p.save()
            p.translate(x+w/2,y)
            p.scale(min(1,w/width),1)
            text(p,-width/2,0,width,h,name,size,color)
            p.restore()
        duration=g.winners_scroll()
        age=elapsed-g.spotlight_delay()
        if age<0:
            text(p,65,164,950,60,'KẾT QUẢ   •   '+str(count)+' NGƯỜI ĐÚNG',34,'#58439f')
            fit(70,223,940,88,'Đáp án  •  '+answer,48,'#08776d')
        else:
            uid=g.finishers[0]
            name=g.people[uid][0]
            key=name.casefold() if g.guests and name.startswith('@') else uid
            actor=(int(key) if key.isdecimal() and len(key)<4 else zlib.crc32(key.encode()))%48
            look=g.looks.get(name.casefold() if name.startswith('@') else uid)
            if look:actor=(actor,*look)
            if getattr(self,'winner_key',None)!=(g.revealed,uid,g.shop.settled):
                self.winner_key=(g.revealed,uid,g.shop.settled)
                self.wallet=(g.shop.balance(uid),sum(k<0 for k in g.shop.owned(uid)))
            coins,cups=self.wallet
            box(p,54,145,972,185,23,'#272054')
            box(p,269,157,236,39,18,'#ffda5c')
            text(p,269,155,236,41,'#1  NHANH NHẤT',24,INK)
            text(p,518,151,470,51,f'{g.times[uid]:.2f} giây     +{g.wins[uid]} điểm'.replace('.',','),30,'#81ffdf')
            fit(265,197,734,65,name,42,'white')
            text(p,255,265,750,49,f'{coins:,} xu    •    {cups} cúp    •    {g.points(uid)} điểm mùa'.replace(',','.'),28,'#ffdf87')
            oval(p,159,309,79,10,'#665cb7')
            for d in (-1,1):star(p,160+d*77,212+d*19,9+3*sin(age*7+d),'#ffe06a')
            p.save()
            p.translate(159,273-10*abs(sin(age*5))*max(0,1-age/2))
            p.scale(.82,.82)
            for d in (-1,1):
                line(p,15*d,9,18*d,36,INK,21)
                line(p,15*d,9,18*d,36,'#688af9',14)
                box(p,21*d-14,33,28,13,6,'#fff6cf',INK,3)
            player(p,actor,age,0,age+.05,True,False,g.shop.outfits.get(uid))
            p.restore()
        if count==1:
            fit(68,381,944,79,'Đáp án  •  '+answer,42,'#08776d')
            text(p,60,455,960,66,'DUY NHẤT 1 NGƯỜI ĐÚNG',30,'#5b409e')
            return
        text(p,65,330,115,42,'HẠNG',22,'#655594')
        text(p,186,330,510,42,f'{count} NGƯỜI ĐÚNG',24,'#655594')
        text(p,705,330,180,42,'THỜI GIAN',22,'#655594')
        text(p,885,330,115,42,'ĐIỂM',22,'#655594')
        limit=min(count,20)
        u=min(1,max(0,1+age/duration)) if duration else 1
        offset=1+max(0,limit-4)*(1-u*u*(3-2*u))
        start=int(offset)
        p.save()
        p.setClipRect(QRectF(55,374,970,186))
        for idx in range(start,min(limit,start+4)):
            uid=g.finishers[idx]
            y=374+(idx-offset)*62
            box(p,60,y+2,960,57,14,{1:'#cee4ff',2:'#ffcb9e'}.get(idx,'#eae6ff'))
            text(p,65,y,115,59,'#'+str(idx+1),30,INK)
            fit(179,y,526,59,g.people[uid][0],32,INK)
            text(p,705,y,180,59,f'{g.times[uid]:.2f} s'.replace('.',','),30,INK)
            text(p,885,y,115,59,'+'+str(g.wins[uid]),31,'#07544c')
        p.restore()

    def board(self,p,g,t,now,elapsed):
        cat,prompt,answers=g.question
        gold=(g.phase=='countdown' and g.rounds%20==19) or (g.phase in ('open','result') and g.number==20)
        if gold:
            box(p,23,151,1034,436,30,'#ffb522',INK,4)
            box(p,36,162,1008,412,24,'#fff0ac','#fffbd4',5)
            for x in (53,1027):
                for y in (185,553):star(p,x,y,10+3*sin(t*5),'#e78817')
        if g.phase=='countdown':
            left=max(0,g.end-now)
            box(p,360,188,360,61,28,'#302863')
            text(p,360,184,360,66,f'MÙA {g.next_season}',34,'#ffdc56')
            text(p,85,253,910,97,'CÂU 20   •   ĐIỂM ×2' if gold else f'CÂU {g.rounds%20+1} / 20',68,'#282253')
            text(p,85,340,910,157,str(max(1,math.ceil(left))),int(106+24*(left%1)),'#008277')
            box(p,160,502,760*min(1,left/3),10,5,'#06b89c')
        elif g.phase=='open':
            left=max(0,g.end-now)
            box(p,71,184,343,63,22,'#302863')
            text(p,72,182,341,65,f'MÙA {g.season}   •   CÂU {g.number}/20',30,'#faf8ff')
            text(p,418,182,366,65,'TOÁN TƯ DUY ×2' if gold else cat.upper(),30,'#51439c')
            accent='#d74353' if left<=5 else '#07796e'
            box(p,794,181,210,68,23,accent)
            text(p,798,178,202,70,f'{math.ceil(left)} GIÂY',36,'#ffffff')
            box(p,74,251,930,6,3,'#ede4c7')
            if left>0:box(p,74,251,max(6,930*left/g.duration),6,3,accent)
            if cat=='Đuổi hình bắt chữ' and answers[0]=='Cá ngựa':
                p.save(); p.translate(98,110)
                puzzle(p,t)
                text(p,375,165,124,128,'+',65,INK)
                text(p,98,301,676,54,'C _     N _ _ _',36,'#303569')
                p.restore()
            else:
                p.setPen(col(INK))
                draw_prompt(p,prompt,font)
            box(p,73,488,454,66,23,'#d9e6ff')
            box(p,552,488,454,66,23,'#adf1d4')
            text(p,73,488,454,66,f'Đã trả lời   {len(g.sent)}',32,'#273973')
            text(p,552,488,454,66,f'Trả lời đúng   {len(g.wins)}',32,'#065b45')
        elif g.phase=='result':
            p.save()
            box(p,14,115,1052,492,36,'#3570ca',INK,6)
            box(p,24,120,1032,467,30,'#ffb522' if gold else '#57dadf',INK,4)
            box(p,36,132,1008,442,24,'#fff0ac' if gold else '#fffae5',INK,4)
            self.results(p,g,max(0,now-g.revealed))
            p.restore()
        elif g.phase=='summary':
            part=min(9,max(0,int((now-g.break_start)//10)))
            def banner(title):
                box(p,140,186,800,62,24,'#302863')
                text(p,144,184,792,64,title,34,'#ffe172')
            if part==0 and g.champion and g.shop.gift is not None and now>=g.break_start+6:
                banner('RƯƠNG VÀNG   •   '+g.champion[1])
                gift=g.shop.gift
                u=min(1,(now-g.break_start-6)*1.8)
                p.save();p.translate(540,406)
                for d in (-1,1):
                    for i in range(4):star(p,d*(110+40*i),-25+22*sin(t*5+i),10+4*sin(t*6+i),'#ffac1d')
                box(p,-86,-34-48*u,172,56,23,'#ffbf2f',INK,5)
                box(p,-85,-9,170,65,10,'#d65d21',INK,5)
                box(p,-85,-9,170,15,5,'#ffdf57',INK,3)
                box(p,-16,-5,32,34,5,'#ffdb47',INK,4)
                oval(p,0,10,5,7,INK)
                p.translate(0,-110*u+3*sin(t*4));p.scale(1.45*u,1.45*u)
                if gift:accessory(p,gift,t)
                else:star(p,0,0,21,'#ffcb24')
                p.restore()
                prize=f'{ITEMS[gift][0]}  ·  !đeo {gift:02}' if gift else 'Đủ bộ  ·  +30 xu'
                text(p,70,475,940,78,prize+f'     |     Vương miện  ·  !cúp {g.season}',31,INK)
            elif part==0:
                banner(f'MÙA {g.season}   •   BỤC VINH DANH')
                for i,(name,score) in enumerate(g.podium):
                    y=265+i*93
                    box(p,85,y,910,80,22,['#ffdb65','#dceafb','#ffcca0'][i])
                    text(p,95,y,100,80,f'#{i+1}',36,INK)
                    text(p,200,y,588,80,name,36,INK)
                    text(p,790,y,190,80,f'{score} đ',37,INK)
                if g.podium:
                    text(p,70,535,940,37,'Xu thưởng   •   #1 +100 và rương vàng     #2 +70     #3 +50',24,'#853e0c')
                if not g.podium:
                    text(p,80,292,920,90,'CHƯA CÓ AI GHI ĐIỂM',46,INK)
                    text(p,80,397,920,72,'Mỗi câu bạn được thử 3 lần!',36,'#007969')
            elif part==1:
                banner('DẤU ẤN MÙA GIẢI')
                text(p,80,260,920,73,f'{len(g.season_players)} người trả lời   •   {g.correct_count} lượt đúng',38,INK)
                if g.fastest:
                    seconds,uid,num=g.fastest
                    text(p,74,346,932,58,f'NHANH NHẤT   •   CÂU {num}   •   {seconds:.2f} GIÂY'.replace('.',','),32,'#07796e')
                    text(p,85,402,910,100,g.people[uid][0],47,INK)
                else:
                    text(p,80,350,920,80,'Gõ đáp án ngay trong chat',41,INK)
                    text(p,80,437,920,60,'Viết không dấu cũng được!',34,'#07796e')
            elif part==2:
                banner('QUÁN QUÂN GẦN ĐÂY')
                for idx,(season,name,points) in enumerate(g.champions):
                    y=263+idx*56
                    box(p,75,y,930,51,16,'#ffdb65' if idx==0 else '#e4e8fa')
                    text(p,85,y,162,48,f'Mùa {season}',27,INK)
                    text(p,245,y,550,48,name,30,INK)
                    text(p,800,y,194,48,f'{points} điểm',28,'#07544c')
                if not g.champions:
                    text(p,75,300,930,85,'Ai sẽ là quán quân đầu tiên?',40,INK)
                    text(p,75,396,930,85,'Đổi nhân vật bằng !tóc 4 hoặc !da 3',34,'#07796e')
            elif 3<=part<9:
                seconds=now-g.break_start-30
                shop(p,int(seconds//6),t,text,math.ceil(60-seconds))
            else:
                if not g.deck and getattr(g,'unique_session',False):
                    banner('ĐÃ HẾT BỘ CÂU HỎI')
                    text(p,80,320,920,100,'Cảm ơn bạn đã tham gia!',48,INK)
                else:
                    banner(f'SẮP BẮT ĐẦU   •   MÙA {g.season+1}')
                    left=max(0,math.ceil(g.break_start+100-now))
                    text(p,80,260,920,68,'Địa lý   •   Lịch sử   •   Toán dễ' if g.bank_file=='quiz-school.txt' else '20 câu hỏi mới',37,INK)
                    text(p,80,326,920,122,str(left) if left else 'SẴN SÀNG',94 if left else 54,'#007969')
                    text(p,80,463,920,67,'Điểm về 0   •   Câu cuối nhân đôi',34,INK)
        else:
            deadline=getattr(g,'lobby_until',None)
            title=f'BẮT ĐẦU SAU {max(1,math.ceil(deadline-now))} GIÂY' if deadline else 'SẴN SÀNG CHINH PHỤC?'
            text(p,70,220,940,100,title,52,INK)
            text(p,90,325,900,67,'Bình luận để lên bục thi đấu',39,'#137e77')
            text(p,90,425,900,56,f'Mùa {g.next_season}   •   20 câu   •   21 bục thi đấu',30,'#5745a1')
    def render(self,g,now=None):
        now=time.time() if now is None else now
        t=now%86400
        key=(id(g),g.phase,g.rounds)
        if key!=self.event:
            self.event=key;self.start=now;self.hits={}
        elapsed=max(0,now-self.start)
        running=g.phase=='open'
        if running:
            for uid in g.sent: self.hits.setdefault((uid,g.attempts[uid]),now)
        people=g.people
        order=g.seats
        guests=g.guests.missing(21-len(order)) if g.guests else []
        im=(self.small_art if self.live_width==720 else self.art).copy()
        p=QPainter(im);p.setRenderHints(QPainter.Antialiasing|QPainter.SmoothPixmapTransform)
        if self.live_width==720:p.scale(2/3,2/3)
        try:
            for d in (1,-1):
                x=540+d*425
                b=x+d*95*sin(t*1.6)
                path(p,'#1458eaff',[(x-10,0),(x+10,0),(b+170,1210),(b-170,1210)],None)
                for j in range(3): star(p,540+d*(380+j*47),58+15*sin(t*2+j),9+5*sin(t*4+j),'#76ffed' if j!=1 else '#ffe471')
            self.board(p,g,t,now,elapsed)
            for row,ranks in enumerate(((20,19,18,17,16,15,14),(13,12,11,10,9,8,7),(6,5,1,0,2,3,4))):
                for j,rank in enumerate(ranks):
                    x=540+(j-3)*147
                    y=787+row*212-(j-3)**2*1.5
                    uid=order[rank] if rank<len(order) else None
                    delay=.06*row+.034*abs(j-3)
                    u=max(0,min(1,(elapsed-delay)/.48))
                    if g.phase=='idle': y+=(1-u)**3*39
                    hit=0;win=0;mode='empty'
                    name,score='#'+str(rank+1),'—'
                    guest=uid is None and rank-len(order)<len(guests)
                    sleeping=guest or (uid is not None and g.sleeping(uid,now))
                    gear=None
                    if uid is not None or guest:
                        if guest:
                            handle,name=guests[rank-len(order)]
                            uid='sleep:'+handle
                            score='Zzz'
                        else:
                            name,score=people[uid][0],g.points(uid)
                        mode='normal'
                        actor_key=name.casefold() if g.guests and name.startswith('@') else uid
                        actor=(int(actor_key) if actor_key.isdecimal() and len(actor_key)<4 else zlib.crc32(actor_key.encode()))%48
                        look=g.looks.get(handle if guest else (name.casefold() if name.startswith('@') else uid))
                        if look:actor=(actor,*look)
                        if sleeping: mode='sleep'
                        elif running and uid in g.sent:
                            hit=sin(pi*min(1,(now-self.hits[uid,g.attempts[uid]])/.56))
                            mode='sent'
                        elif g.phase=='result' and uid in g.sent:
                            mode='correct' if uid in g.wins else 'miss'
                            if uid in g.wins: win=max(0,elapsed-delay*2)
                        p.save()
                        p.translate(x,y)
                        stamp,msg=g.shop.bubbles.get(uid,(-100,''))
                        showing=0<=now-stamp<5
                        gear=g.shop.outfits.get(uid)
                        if guest and not gear:
                            gear=g.shop.outfits.get('web:'+handle)
                        p.scale(.86,.79)
                        jump=0
                        if running and elapsed<2.5 and int(elapsed*12)%21==rank:
                            head(actor,2,bool(gear and gear.get("eyes")),bool(gear and gear.get("hat")))
                        wake=now-g.woke.get(uid,-100)
                        if 0<=wake<.65:
                            jump=sin(pi*wake/.65)
                            p.translate(0,-22*jump)
                            for side in (-1,1):
                                star(p,side*58,-65-25*jump,13*jump,'#ffec81')
                                star(p,side*(43+20*jump),-102+16*jump,8*jump,'white')
                                star(p,side*(57+13*jump),-28-14*jump,7*jump,'#73f6ed')
                        player(p,actor,t,hit,win,rank==0 and not sleeping,sleeping,gear)
                        if sleeping:
                            for z in range(3):
                                f=(t*.46+rank*.17+z/3)%1
                                p.setOpacity(min(1,f*6,(1-f)*5))
                                text(p,22+f*24+3*sin(f*pi),-93-f*44,34,36,'Z',int(15+12*f),'#a8faff')
                        p.restore()
                        if showing:
                            lift=13 if (gear and gear.get('hat') in (8,10,12)) or rank==0 else 0
                            bubble(p,x,y-lift-17*jump,msg,t,text,now-stamp)
                    p.save();p.translate(x,y)
                    oval(p,0,1,25,7,'#192243',INK,2)
                    box(p,-17,-12+hit*6,34,15,7,'#5effb9' if mode=='correct' else '#ff5359',INK,3)
                    line(p,-8,-8+hit*6,0,-8+hit*6,'#ffb5a6',3)
                    if hit>.4:
                        oval(p,39*(1-hit),-10,10,10,palette(actor)[0],INK,3)
                    p.drawImage(-74,0,self.stand(name,score,rank,mode,(gear or {}).get("stand")))
                    width=QFontMetricsF(font(20)).horizontalAdvance(name)
                    if width>118:
                        p.save()
                        p.setClipRect(QRectF(-59,14,118,38))
                        p.setFont(font(20)); p.setPen(col(INK))
                        distance=width-118
                        duration=distance/45
                        clock=(t+rank*1.57)%(duration+3.5)
                        offset=min(distance,max(0,(clock-2)*45))
                        p.drawText(QRectF(-59-offset,14,width+4,38),Qt.AlignLeft|Qt.AlignVCenter,name)
                        p.restore()
                    if rank<3 and uid is not None and not sleeping:
                        star(p,-57+114*((t*.55+rank*.3)%1),8,6+3*sin(t*6),'white')
                    if mode=='correct' and 0<win<1.9:
                        p.save()
                        p.setOpacity(min(1,win/.18,(1.9-win)/.4))
                        offset=-52-48*(1-(1-min(1,win/1.45))**2)
                        box(p,6,offset-17,62,34,12,'#64ffc3',INK,3)
                        text(p,6,offset-18,62,34,'+'+str(g.wins[uid]),21,INK)
                        p.restore()
                    if hit>.15:
                        for d in (-1,1):star(p,32*d,-22,10*hit,'#ffea66')
                    p.restore()
            if g.phase=='result' and g.wins and elapsed<3.7:
                for j in range(48):
                    x=(j*137+30*sin(t*4+j))%1080
                    y=elapsed*(335+15*(j%8))-j*7
                    if 0<y<1200 and (y>580 or x<64 or x>1016):
                        p.save();p.translate(x,y);p.rotate(j*33+t*126)
                        box(p,-4,-8,8,16,2,['#ff6475','#ffdc46','#6dffcc','#9e89ff'][j%4])
                        p.restore()
            caption=('CHƠI THỬ    /    ' if g.demo else '')+('GÕ ĐÁP ÁN • 3 LƯỢT / CÂU' if running else 'BÌNH LUẬN ĐỂ THAM GIA')
            if not running or int(t)%16<5:
                caption=('!nam   •   !nữ   •   !tóc 1–8   •   !da 1–6   •   !reset','THỬ GÕ   !tóc xoăn   •   !tóc dài   •   !da 3')[int(t//8)%2]
            if g.phase=='summary':caption=f'TỔNG KẾT MÙA {g.season}   •   !tóc 1–8   •   !da 1–6'
            if running and g.number==20:caption='CÂU VÀNG   •   20 / 14 / 10 / 6 / 4 / 2 ĐIỂM'
            if int(t)%15<5 and g.phase!='summary' and not (running and g.number==20):
                caption='!điểmdanh +20 xu   •   !xu   •   !kho   •   !shop'
            footer(p,t)
            owner=g.shop.inventory(now)
            notice=None if owner is not None else g.shop.ticker(now)
            if owner is not None:
                inventory_bar(p,g,owner,t)
            elif notice:
                box(p,54,1354,972,96,30,'#32235e','#ffce60',3)
                text(p,70,1360,940,83,notice,25,'#ffecad')
            elif g.phase=='summary' and 30<=now-g.break_start<90:
                box(p,54,1350,972,108,27,'#28214e','#54dac8',3)
                text(p,70,1352,940,50,'Gõ  kho đồ  để xem nhân vật và mã phụ kiện',32,'#ffe884')
                text(p,70,1403,940,44,'xu  •  điểm danh  •  mặc 01  •  tháo 01  •  kho đồ 2',26,'#a9fff0')
            else:text(p,85,1406,910,42,caption,25,'#a9fff0')
        finally:
            p.end()
        return im

