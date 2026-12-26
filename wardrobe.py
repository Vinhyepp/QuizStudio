"""Local-only wardrobe. No YouTube writes."""
import time,re
from collections import OrderedDict
from datetime import datetime,timezone,timedelta

# id -> display name, price, layer
ITEMS={
  1:('Mũ dâu',20,'hat'),2:('Nơ đào',20,'bow'),3:('Kính đêm',35,'eyes'),
  4:('Tai mèo',45,'hat'),5:('Nơ biển',50,'bow'),6:('Mũ gấu',60,'hat'),
  7:('Kính tim',70,'eyes'),8:('Tai thỏ',85,'hat'),9:('Nơ sao',100,'bow'),
  10:('Mũ phép',120,'hat'),11:('Kính băng',140,'eyes'),12:('Mũ rồng',180,'hat')
}
COLLECTIONS=[
    ('wings', 'Cánh mây|Cánh dơi|Cánh bướm|Cánh lửa|Cánh băng|Cánh lá'),
    ('pet',   'Mèo mun|Cún bông|Thỏ sữa|Ong mật|Cá nóc|Cú đêm'),
    ('aura',  'Vầng nắng|Trăng non|Cầu vồng|Sao băng|Cực quang|Quỹ đạo'),
    ('stand', 'Bục san hô|Bục sóng|Bục mật|Bục ngọc|Bục sét|Bục sao'),
    ('hat',   'Mũ ếch|Mũ bí đỏ|Mũ biển|Mũ tiệc|Mũ phi công|Mũ cáo'),
    ('eyes',  'Kính sao|Kính mèo|Kính tròn|Kính số|Kính lặn|Kính nhạc'),
    ('bow',   'Nơ sen|Nơ dơi|Cà vạt|Khăn đỏ|Chuông nhỏ|Nơ ngọc'),
    ('fx',    'Tim bay|Bọt biển|Tuyết rơi|Chớp tím|Hoa đào|Đom đóm')
]
for group,(layer,titles) in enumerate(COLLECTIONS):
    for pos,title in enumerate(titles.split('|')):
        ITEMS[13+group*6+pos]=(title,(45,70,95,130,160,200)[pos],layer)
def day():
    return datetime.now(timezone(timedelta(hours=7))).date().isoformat()

class Wardrobe:
    def __init__(self,db):
        self.db=db
        db.execute('CREATE TABLE IF NOT EXISTS wallets(owner TEXT PRIMARY KEY, coins INTEGER DEFAULT 0 CHECK(coins>=0), daily TEXT)')
        db.execute('CREATE TABLE IF NOT EXISTS gear(owner TEXT, item INTEGER, layer TEXT, PRIMARY KEY(owner,item), UNIQUE(owner,layer))')
        self.outfits={}
        for owner,item,layer in db.execute('SELECT owner,item,layer FROM gear WHERE layer IS NOT NULL'):
            self.outfits.setdefault(owner,{})[layer]=item
        self.bubbles={}
        self.queue=OrderedDict()
        self.ribbon=None
        self.streak={}
        self.entries={}
        self.pages={}
        self.requests=OrderedDict()
        self.current=None
        self.inventory_until=0
        self.inventory_ids=[]
        self.page=0
        self.last={}
        self.gift=None
        self.settled=True

    def notify(self,g,uid,msg,wide=False):
        now=time.time()
        if uid in g.seats and not wide:
            self.bubbles[uid]=(now,msg)
        else:
            self.queue[uid]=(now,g.people[uid][0]+'   •   '+msg)
            if len(self.queue)>24:self.queue.popitem(last=False)

    def ticker(self,now):
        if self.ribbon and now<self.ribbon[0]+3:return self.ribbon[1]
        self.ribbon=None
        while self.queue:
            _,(stamp,msg)=self.queue.popitem(last=False)
            if now-stamp<60:
                self.ribbon=(now,msg)
                return msg

    def credit(self,uid,n):
        self.db.execute('INSERT INTO wallets(owner,coins) VALUES(?,?) ON CONFLICT(owner) DO UPDATE SET coins=coins+excluded.coins',(uid,n))

    def balance(self,uid):
        return (self.db.execute('SELECT coins FROM wallets WHERE owner=?',(uid,)).fetchone() or (0,))[0]

    def owned(self,uid):
        return [r[0] for r in self.db.execute('SELECT item FROM gear WHERE owner=? ORDER BY item',(uid,))]

    def inventory(self,now):
        if self.current is not None and now<self.inventory_until:
            return self.current
        self.current=None
        if self.requests:
            uid,requested=self.requests.popitem(last=False)
            self.current=uid
            self.inventory_until=now+6
            self.inventory_ids=[i for i in self.owned(uid) if i in ITEMS]
            pages=max(1,(len(self.inventory_ids)+5)//6)
            self.page=(requested-1 if requested else self.pages.get(uid,0))%pages
            self.pages[uid]=self.page+1
        return self.current

    def command(self,g,uid,cmd):
        view=re.fullmatch(r'kho(?:do)?([0-9]{1,2})?',cmd)
        if view:
            if len(self.requests)<30 or uid in self.requests:
                self.requests[uid]=int(view[1] or 0)
            else:self.notify(g,uid,'Kho đang bận')
            return True
        if re.fullmatch(r'mac[0-9]+',cmd):cmd='deo'+cmd[3:]
        match=re.fullmatch(r'(mua|deo|cup|thao|shop)([0-9]{1,8})',cmd)
        if not match and cmd not in ('xu','shop','diemdanh','kho','thao','mua','deo'):return False
        now=time.time()
        if now-self.last.get((uid,cmd),-100)<1:return True
        self.last[uid,cmd]=now
        if len(self.last)>2048:self.last={k:t for k,t in self.last.items() if now-t<1}
        msg=''
        wide=False
        db=self.db
        if cmd=='xu':msg=f'{self.balance(uid)} xu'
        elif cmd=='shop':msg='60 món  •  !shop 13 xem giá  •  !mua 13';wide=True
        elif cmd=='diemdanh':
            today=day()
            with db:
                self.credit(uid,0)
                ok=db.execute('UPDATE wallets SET coins=coins+20,daily=? WHERE owner=? AND daily IS NOT ?',(today,uid,today)).rowcount
            msg='+20 xu' if ok else 'Đã nhận'
        elif cmd=='thao':
            with db:db.execute('UPDATE gear SET layer=NULL WHERE owner=?',(uid,))
            self.outfits.pop(uid,None)
            msg='Đã tháo'
        elif match:
            action,n=match.groups()
            item=int(n)
            if action=='shop':
                msg=(f'{item:02} {ITEMS[item][0]}  •  {ITEMS[item][1]} xu  •  !mua {item:02}' if item in ITEMS else 'Mã từ 01–60')
                self.notify(g,uid,msg,True)
                return True
            if action=='thao':
                outfit=self.outfits.get(uid,{})
                if item in outfit.values():
                    with db:db.execute('UPDATE gear SET layer=NULL WHERE owner=? AND item=?',(uid,item))
                    outfit.pop(ITEMS[item][2] if item>0 else 'hat',None)
                    msg='Đã tháo'
                else:msg='Chưa đeo'
                self.notify(g,uid,msg)
                return True
            if action=='cup':item=-item;action='deo'
            if item not in ITEMS and item>=0:msg='Sai mã'
            else:
                layer=ITEMS[item][2] if item>0 else 'hat'
                with db:
                    db.execute('BEGIN IMMEDIATE')
                    mine=item in self.owned(uid)
                    if not mine and action=='deo':msg='Chưa có'
                    elif not mine:
                        cost=ITEMS[item][1]
                        if db.execute('UPDATE wallets SET coins=coins-? WHERE owner=? AND coins>=?',(cost,uid,cost)).rowcount:
                            db.execute('INSERT INTO gear VALUES(?,?,NULL)',(uid,item))
                            msg=f'-{cost} xu'
                        else:msg='Thiếu xu'
                    if mine or msg.startswith('-'):
                        db.execute('UPDATE gear SET layer=NULL WHERE owner=? AND layer=?',(uid,layer))
                        db.execute('UPDATE gear SET layer=? WHERE owner=? AND item=?',(layer,uid,item))
                        if mine:msg='Đã đeo'
                if msg=='Đã đeo' or msg.startswith('-'):
                    self.outfits.setdefault(uid,{})[layer]=item
                    g.woke[uid]=now
                    if uid==self.current and item>0 and item not in self.inventory_ids:
                        self.inventory_ids=[i for i in self.owned(uid) if i in ITEMS]
                        self.page=self.inventory_ids.index(item)//6
        else:msg='VD !'+cmd+' 01'
        self.notify(g,uid,msg,wide)
        return True

    def settle(self,g):
        if self.settled or g.phase!='result':return
        with self.db:
            for uid in g.sent:self.entries[uid]=self.entries.get(uid,0)+1
            self.streak={u:self.streak.get(u,0)+1 for u in g.finishers}
            for rank,uid in enumerate(g.finishers):
                bonus=15 if self.streak[uid]%5==0 else 0
                self.credit(uid,(5 if rank==0 else 2)+bonus)
                if bonus:self.notify(g,uid,'+15 xu')
        self.settled=True

    def prizes(self,g):
        self.gift=None
        for uid,total in self.entries.items():
            if total==20:self.credit(uid,30)
        for pos,uid in enumerate(g.rank()[:3]):
            if g.points(uid)<=0:break
            amount=(100,70,50)[pos]
            self.credit(uid,amount)
            self.notify(g,uid,f'+{amount} xu')
            if pos==0:
                owned=self.owned(uid)
                item=next((k for k in ITEMS if k not in owned),None)
                self.db.execute('INSERT OR IGNORE INTO gear VALUES(?,?,NULL)',(uid,-g.season))
                if item:self.db.execute('INSERT INTO gear VALUES(?,?,NULL)',(uid,item))
                else:self.credit(uid,30)
                self.gift=item or 0
