import json, time, re, unicodedata, random, sqlite3, urllib.parse
from pathlib import Path

from wardrobe import Wardrobe
from guests import Guests,identity

AWARDS=(10,7,5,3,2,1)
SCHOOL='quiz-school.txt'
SLOTS='Địa lý|Lịch sử|Toán dễ|Động vật|Tiếng Việt|Thực vật|Hoạt hình|Khoa học|Ẩm thực|Tiếng Anh|Sinh học|Văn học|Hình học|Đời sống|Thiên nhiên|Văn hóa|Thể thao|Hóa học|Tục ngữ|Toán tư duy'.split('|')
BASE=Path(__file__).resolve().parent
def norm(s):
    s=unicodedata.normalize('NFD',s.casefold().replace('đ','d'))
    return ''.join(ch for ch in s if ch.isalnum())

def close_guess(guess,answers):
    # One letter added, omitted, swapped or replaced, never a different number.
    if len(guess)<4 or not guess.isalpha(): return False
    for answer in answers:
        if not answer.isalpha() or len(answer)<4 or guess==answer: continue
        a,b=sorted((guess,answer),key=len)
        if len(b)-len(a)>1: continue
        diff=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
        if len(a)<len(b):
            i=diff[0] if diff else len(a)
            if a[i:]==b[i+1:]: return True
        elif len(diff)==1: return True
        elif len(diff)==2 and diff[1]==diff[0]+1 and a[diff[0]:diff[1]+1]==b[diff[0]:diff[1]+1][::-1]: return True
    return False

def questions(bank_file='cauhoi.txt'):
    rows=[]
    for line in (BASE/bank_file).read_text('utf-8-sig').splitlines():
        if not line.strip(): continue
        category,prompt,*answers=[v.strip() for v in line.split('|')]
        if not answers or not category or not prompt or len(prompt)>120 or any(not norm(a) or len(a)>40 for a in answers):
            raise ValueError(line)
        rows.append((category,prompt,answers))
    if not rows: raise ValueError('Thiếu câu hỏi')
    return rows

def video_id(raw):
    raw=raw.strip()
    if re.fullmatch('[a-zA-Z0-9_-]{11}',raw): return raw
    u=urllib.parse.urlsplit(raw if '://' in raw else 'https://'+raw)
    parts=u.path.strip('/').split('/')
    vid=''
    if u.hostname=='youtu.be': vid=parts[0]
    elif u.hostname in ('youtube.com','m.youtube.com','www.youtube.com'):
        if parts==['watch']: vid=urllib.parse.parse_qs(u.query).get('v',[''])[0]
        elif len(parts)==2 and parts[0]=='live': vid=parts[1]
    if not re.fullmatch('[a-zA-Z0-9_-]{11}',vid): raise ValueError('Cần link video đang live hoặc ID 11 ký tự')
    return vid

class Game:
    def __init__(self,db=':memory:',demo=True):
        self.demo=demo
        self.guests=None
        self.last_seen={}
        self.woke={}
        if not demo and Path(db).resolve() in (BASE/'public.sqlite',BASE/'web-live.sqlite'):
            self.guests=Guests(BASE/'daily.sqlite')
        self.db=sqlite3.connect(db)
        self.shop=Wardrobe(self.db)
        self.db.execute('CREATE TABLE IF NOT EXISTS players(id TEXT PRIMARY KEY,name TEXT,score INTEGER)')
        self.db.execute('CREATE TABLE IF NOT EXISTS looks(handle TEXT PRIMARY KEY, gender INTEGER, hair INTEGER, skin INTEGER)')
        self.looks={k:(g,h,c) for k,g,h,c in self.db.execute('SELECT * FROM looks')}
        self.people={i:[n,s] for i,n,s in self.db.execute('SELECT * FROM players ORDER BY rowid')}
        if demo:
            for i,name in enumerate('Vinh Minh Linh Huy Mai Long Lan Đạt Chi Thi Đức Hoa Nam Tú Hà Sơn My Kim Bảo Vy An'.split()):
                self.people[str(i)]=['@'+('VinhQuiz' if not i else name),250-i*10]
        self.db.execute('CREATE TABLE IF NOT EXISTS champions (season INTEGER, name TEXT, points INTEGER)')
        self.season_base=1
        self.champions=[]
        if not demo:
            with self.db:
                self.db.execute('BEGIN IMMEDIATE')
                self.db.execute('CREATE TABLE IF NOT EXISTS season_state(id INTEGER PRIMARY KEY CHECK(id=1), completed INTEGER NOT NULL)')
                if not self.db.execute('SELECT 1 FROM season_state').fetchone():
                    last=0
                    for rowid,number in self.db.execute('SELECT rowid,season FROM champions ORDER BY rowid').fetchall():
                        last=max(last+1,number or 0)
                        if number!=last:self.db.execute('UPDATE champions SET season=? WHERE rowid=?',(last,rowid))
                    self.db.execute('INSERT INTO season_state VALUES(1,?)',(last,))
                self.db.execute('CREATE UNIQUE INDEX IF NOT EXISTS champion_season ON champions(season)')
                self.season_base=self.db.execute('SELECT completed+1 FROM season_state').fetchone()[0]
                self.champions=self.recent_champions()
        self.season=self.season_base
        self.season_scores={}
        self.active=dict.fromkeys(self.people) if demo else {}
        self.seats=[]
        self.reseat()
        self.bank_file='cauhoi.txt'
        self.bank=questions()
        self.deck=[]
        self.question=self.bank[0]
        self.phase='idle'
        self.number=0
        self.rounds=0
        self.season_players=set()
        self.correct_count=0
        self.fastest=None
        self.reset_round()
    def reset_round(self):
        self.near=set()
        self.sent=set()
        self.attempts={}
        self.wins={}
        self.times={}
        self.finishers=[]
        self.bots=[]
    def points(self,uid):
        if self.demo and not getattr(self,'rounds',0): return self.people[uid][1]
        return self.season_scores.get(uid,0)
    def recent_champions(self):
        return list(self.db.execute('SELECT season,name,points FROM champions ORDER BY season DESC LIMIT 5'))

    @property
    def next_season(self):
        return self.season_base+self.rounds//20

    def finish_season(self):
        if self.phase!='result' or self.number!=20:return
        self.shop.settle(self)
        self.phase='summary'
        self.break_start=time.time()
        self.end=self.break_start+100
        self.podium=[(self.people[k][0],self.points(k)) for k in self.rank() if self.points(k)>0][:3]
        self.break_part=0
        self.champion=None
        if not self.demo:
            with self.db:
                self.db.execute('BEGIN IMMEDIATE')
                completed=self.db.execute('SELECT completed FROM season_state').fetchone()[0]
                # Another window may have finished a season since this one opened.
                if completed>=self.season:
                    self.season_base+=completed+1-self.season
                    self.season=completed+1
                self.db.execute('UPDATE season_state SET completed=? WHERE id=1',(self.season,))
                if self.podium:
                    self.champion=(self.season,*self.podium[0])
                    self.db.execute('INSERT INTO champions VALUES(?,?,?)',self.champion)
                self.shop.prizes(self)
                self.champions=self.recent_champions()
        elif self.podium:
            with self.db:self.shop.prizes(self)
            self.champion=(self.season,*self.podium[0])
            self.champions=([self.champion]+self.champions)[:5]

    def rank(self):

        # Python's stable sort keeps incumbents ahead of tied challengers.
        current=set(self.seats)
        pool=self.seats+[i for i in self.active if i not in current]
        return sorted(pool,key=lambda i:-self.points(i))
    def reseat(self):
        self.seats=self.rank()[:21]
    def join(self,uid,name):
        if not uid or uid in self.active: return False
        name=' '.join(name.split())[:100] or 'Khách'
        if self.demo and not name.startswith('@'): name='@'+name.replace(' ','')
        old=self.people.get(uid,['',0])
        if old[0].startswith('@') and not name.startswith('@'): name=old[0]
        self.people[uid]=[name,old[1]]
        self.active[uid]=None
        self.reseat()
        return True
    def winners_scroll(self):
        n=len(self.finishers)
        return 0 if n<=4 else min(4.,1.2+.18*(n-4))

    def spotlight_delay(self):
        return self.answer_seconds+self.winners_scroll()

    def select_bank(self,filename):
        if self.phase!='idle': return
        self.bank=questions(filename)
        self.bank_file=filename
        self.deck=[]
        self.question=self.bank[0]
        self.season=self.season_base
        self.season_scores.clear()
        self.rounds=self.number=0
        self.reseat()
        self.reset_round()
    def use_fresh_bank(self,history):
        self.db.execute('ATTACH DATABASE ? AS history',(str(history),))
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS history.aired(prompt TEXT PRIMARY KEY, shown INTEGER)')
            if self.db.execute("SELECT 1 FROM main.sqlite_master WHERE name='aired'").fetchone():
                self.db.execute('INSERT OR IGNORE INTO history.aired SELECT prompt,shown FROM main.aired')
        self.unique_session=True
        self.reload_seasons()
        if self.bank:self.question=self.bank[0]

    def reload_seasons(self):
        if self.rounds and (self.phase!='summary' or self.number!=20):
            return False
        source=questions(self.bank_file)
        seen={r[0] for r in self.db.execute('SELECT prompt FROM history.aired')}
        pending=[]
        for item in source:
            key=norm(item[1])
            if key and key not in seen:
                pending.append(item)
                seen.add(key)
        if not pending and self.deck:return False
        if self.bank_file==SCHOOL:
            offset=(-len(pending))%20
            if (self.rounds and self.rounds%20!=offset) or any(row[0]!=SLOTS[(i+offset)%20] for i,row in enumerate(pending)):
                raise ValueError('Thứ tự 20 chủ đề không hợp lệ')
            if not self.rounds:self.rounds=offset
        if self.bank_file=='quiz-1000.txt':
            pending=arrange_seasons(pending)
        self.bank=pending
        self.deck=pending[::-1]
        return True

    def reserve_next(self):
        while self.deck:
            with self.db:
                if self.db.execute('INSERT OR IGNORE INTO history.aired VALUES(?,?)',(norm(self.deck[-1][1]),int(time.time()))).rowcount:
                    return True
            self.deck.pop()
        return False
    def refill(self):
        if self.bank_file==SCHOOL:
            self.deck=self.bank[::-1]
            return
        if self.bank_file in ('cauhoi-de.txt','cauhoi-tiep.txt') and not self.rounds:
            self.deck=self.bank[::-1]
            return
        # Interleave formats while preserving a full cycle without replacement.
        groups={}
        for row in self.bank:
            groups.setdefault(row[0],[]).append(row)
        for group in groups.values(): random.shuffle(group)
        previous=self.question[0] if self.rounds else None
        result=[]
        while groups:
            options=[c for c in groups if c!=previous] or list(groups)
            largest=max(options,key=lambda c:len(groups[c]))
            if len(groups[largest])*2>=sum(map(len,groups.values())):
                category=largest
            else:
                category=random.choices(options,weights=[len(groups[c]) for c in options])[0]
            result.append(groups[category].pop())
            if not groups[category]: del groups[category]
            previous=category
        if self.rounds and len(result)>1 and result[0]==self.question:
            result[0],result[1]=result[1],result[0]
        if not self.rounds:
            warm=[]
            for category,limit in [('Từ hai nghĩa',1),('Tục ngữ',4),('Văn học',3),('Đảo từ',4),('Ghép từ',1)]:
                choices=[q for q in result if q[0]==category and len(q[2][0].split())<=limit]
                if choices:
                    pick=random.choice(choices)
                    warm.append(pick)
                    result.remove(pick)
            result=warm+result
        self.deck=result[::-1]
    def start(self,duration=45,now=None):
        self.shop.settle(self)
        self.shop.settled=False
        if not self.deck: self.refill()
        self.question=self.deck.pop()
        self.reset_round()
        self.rounds+=1
        self.season=self.season_base+(self.rounds-1)//20
        self.number=(self.rounds-1)%20+1
        if self.number==1:
            self.shop.entries.clear()
            self.shop.streak.clear()
            self.season_players.clear()
            self.correct_count=0
            self.fastest=None
            self.season_scores.clear()
            self.reseat()
        self.phase='open' 
        if self.number==20:duration=60
        self.duration=duration
        self.begin=time.time() if now is None else now
        self.end=self.begin+duration
        self.cutoff=self.end
        self.grace=0
        if self.demo:
            self.bots=sorted((self.begin+random.uniform(4,duration-1),str(i)) for i in random.sample(range(21),10))
    def customize(self,uid,body):
        raw=unicodedata.normalize('NFC',body.strip().casefold())
        explicit=raw.startswith('!')
        cmd=norm(raw)
        if not explicit and cmd.startswith('mac') and cmd[3:].isdigit() and not re.fullmatch(r'(mặc|mac) +[0-9]{1,2}',raw):return False
        if not explicit:
            if not re.fullmatch(r'[a-zA-ZÀ-ỹĐđ0-9 ]+',raw):return False
            if self.phase in ('open','result') and any(cmd==norm(a) for a in self.question[2]):return False
            # Do not buy an item for a message such as "mùa 15".
            if cmd.startswith('mua') and not re.fullmatch(r'mua +[0-9]{1,2}',raw):return False
        if self.shop.command(self,uid,cmd):return True
        key=identity(uid,self.people[uid][0])
        values=list(self.looks.get(key,(-1,-1,-1)))
        if cmd in ('reset','macdinh'):
            values=[-1,-1,-1]
        else:
            for i,choices in enumerate((('nam','nu'),('nhon','haiben','mu','xoan','bui','tainghe','dai','ngan'),('sang','tuoi','am','ngam','nau','dam'))):
                prefix=('gioitinh','toc','da')[i]
                v=cmd[len(prefix):] if cmd.startswith(prefix) else cmd if i==0 else ''
                if v in choices:values[i]=choices.index(v)
                elif v in [str(j+1) for j in range(len(choices))] and cmd.startswith(prefix):values[i]=int(v)-1
                else:continue
                break
            else:return explicit
        if tuple(values)!=self.looks.get(key):
            self.looks[key]=tuple(values)
            with self.db:self.db.execute('INSERT OR REPLACE INTO looks VALUES(?,?,?,?)',(key,*values))
            self.woke[uid]=time.time()
        return True

    def submit(self,uid,name,answer,stamp):
        if not uid: return None
        self.join(uid,name)
        now=time.time()
        if self.guests:
            key=identity(uid,self.people[uid][0])
            if self.sleeping(uid,now) or (uid not in self.last_seen and any(k==key for k,_ in self.guests.rows)):
                self.woke[uid]=now
            self.guests.remember(uid,self.people[uid][0],False)
        self.last_seen[uid]=now
        if self.customize(uid,answer):return None
        late=self.phase=='result' and self.grace>0 and time.time()<self.cutoff+self.grace
        if not (self.phase=='open' or late) or not self.begin<=stamp<self.cutoff or uid in self.wins or self.attempts.get(uid,0)>=3: return None
        guess=norm(answer)
        if not guess: return None
        accepted={norm(a) for a in self.question[2]}
        ok=guess in accepted
        if not ok and guess in {'xinchao','chao','hello','hi','guiloichao','thamgia'}: return None
        self.attempts[uid]=self.attempts.get(uid,0)+1
        if self.guests and uid not in self.sent:
            self.guests.remember(uid,self.people[uid][0],True)
        self.sent.add(uid)
        self.season_players.add(uid)
        if not ok:
            if close_guess(guess,accepted): self.near.add(uid)
            return 0
        self.near.discard(uid)
        self.times[uid]=stamp-self.begin
        self.correct_count+=1
        if not self.fastest or self.times[uid]<self.fastest[0]:
            self.fastest=(self.times[uid],uid,self.number)
        self.finishers=sorted(self.times,key=self.times.get)
        revised={k:(2 if self.number==20 else 1)*AWARDS[min(len(AWARDS)-1,i)] for i,k in enumerate(self.finishers)}
        changed=[]
        for k,points in revised.items():
            diff=points-self.wins.get(k,0)
            if diff:
                self.season_scores[k]=self.points(k)+diff
                self.people[k][1]+=diff
                changed.append((k,*self.people[k]))
        if not self.demo:
            with self.db:
                self.db.executemany('INSERT OR REPLACE INTO players VALUES(?,?,?)',changed)
        self.wins=revised
        self.reseat()
        if late: self.set_result_end()
        return revised[uid]
    def reveal(self,grace=0):
        self.revealed=time.time()
        self.cutoff=min(self.end,self.revealed)
        self.grace=grace
        self.answer_seconds=max(2.5,grace)
        self.phase='result'
        self.set_result_end()
        if not grace:self.shop.settle(self)
    def set_result_end(self):
        self.end=self.revealed+(self.spotlight_delay()+4 if self.wins else 6)
    def identify(self,uid,handle):
        if uid not in self.people or not handle.startswith('@'): return
        if self.guests and uid in self.active and self.people[uid][0]!=handle:
            self.guests.rename(uid,self.people[uid][0],handle)
        self.people[uid][0]=handle
        if not self.demo:
            with self.db:
                self.db.execute('UPDATE players SET name=? WHERE id=?',(handle,uid))
    def sleeping(self,uid,now):
        return uid in self.last_seen and now-self.last_seen[uid]>=120 and not self.demo
    def close(self):
        if self.guests: self.guests.close()
        self.db.close()


def arrange_seasons(rows):
    # Preserve a curated order. Repair split seasons after a partial session.
    if all(len({r[0] for r in rows[i:i+20]})==len(rows[i:i+20]) for i in range(0,len(rows),20)):
        return rows
    from collections import defaultdict,deque
    queues=defaultdict(deque)
    for index,row in enumerate(rows):
        queues[row[0]].append((index,row))
    out=[]
    while queues:
        left=len(rows)-len(out)
        batches=(left+19)//20
        tags=sorted(queues,key=lambda t:(len(queues[t])<batches,queues[t][0][0]))[:20]
        if left>=20 and len(tags)<15:
            raise ValueError('Cần ít nhất 15 chủ đề mỗi mùa')
        for tag in tags:
            out.append(queues[tag].popleft()[1])
            if not queues[tag]:del queues[tag]
        for _ in range(min(left,20)-len(tags)):
            if not queues:break
            tag=max(queues,key=lambda t:len(queues[t]))
            out.append(queues[tag].popleft()[1])
            if not queues[tag]:del queues[tag]
    return out
