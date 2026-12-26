"""Daily guest list. Stand-ins are never inserted into the live ranking."""
import sqlite3,time


def day():
    return time.strftime('%Y-%m-%d')

def identity(uid,name):
    return name.casefold() if name.startswith('@') else uid

class Guests:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute('''CREATE TABLE IF NOT EXISTS activity(
            day TEXT, handle TEXT, name TEXT, rounds INTEGER DEFAULT 0,
            seed INTEGER DEFAULT 0, PRIMARY KEY(day,handle))''')
        self.current=''
        self.awake=set()
        self.rows=[]
        self.refresh()

    def refresh(self):
        self.current=day()
        self.rows=list(self.db.execute('''
            WITH recent AS (
                SELECT handle,name,day,rounds,seed,
                       ROW_NUMBER() OVER (PARTITION BY handle ORDER BY day DESC) AS newest
                FROM activity WHERE day IN (
                    SELECT DISTINCT day FROM activity WHERE day<=?
                    ORDER BY day DESC LIMIT 7
                )
            )
            SELECT handle,MAX(CASE WHEN newest=1 THEN name END)
            FROM recent GROUP BY handle
            ORDER BY SUM(rounds) DESC,MAX(day) DESC,MAX(seed) DESC,handle
            LIMIT 21''',(self.current,)))

    def remember(self,uid,name,answered):
        handle=identity(uid,name)
        if self.current!=day():
            self.refresh()
        if handle in self.awake and not answered: return
        self.awake.add(handle)
        with self.db:
            self.db.execute('''INSERT INTO activity(day,handle,name,rounds) VALUES(?,?,?,?)
                ON CONFLICT(day,handle) DO UPDATE SET name=excluded.name,rounds=rounds+excluded.rounds''',
                (self.current,handle,name,int(answered)))

    def rename(self,uid,old,new):
        key=identity(uid,old)
        target=identity(uid,new)
        if key==target:return
        self.awake.add(target)
        with self.db:
            row=self.db.execute('SELECT rounds,seed FROM activity WHERE day=? AND handle=?',(day(),key)).fetchone()
            if row:
                self.db.execute('''INSERT INTO activity(day,handle,name,rounds,seed) VALUES(?,?,?,?,?)
                    ON CONFLICT(day,handle) DO UPDATE SET name=excluded.name,
                    rounds=rounds+excluded.rounds,seed=max(seed,excluded.seed)''',(day(),target,new,*row))
                self.db.execute('DELETE FROM activity WHERE day=? AND handle=?',(day(),key))
        self.refresh()

    def missing(self,slots):
        if self.current!=day(): self.refresh()
        return [(k,n) for k,n in self.rows if k not in self.awake][:slots]

    def close(self):
        self.db.close()
