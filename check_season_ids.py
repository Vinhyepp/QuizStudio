from game import Game,sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path
with TemporaryDirectory() as tmp:
    file=Path(tmp)/'champions.db'
    db=sqlite3.connect(file)
    db.execute('CREATE TABLE champions(season INTEGER,name TEXT,points INTEGER)')
    db.executemany('INSERT INTO champions VALUES(?,?,?)',[(n,'@x',i) for i,n in enumerate([1,2,1,2,3])])
    db.commit()
    db.close()
    a=Game(file,False)
    b=Game(file,False)
    assert a.champions==[(i,'@x',i-1) for i in range(5,0,-1)]
    def finish(g,expected,winner=True):
        g.select_bank('quiz-school.txt')
        for i in range(20):
            g.start()
            if winner:g.submit('test','@test',g.question[2][0],g.begin+1)
            g.reveal()
        g.finish_season()
        assert g.season==expected and g.next_season==expected+1
        if winner:assert g.champion==(expected,'@test',210)
        g.close()
    finish(a,6)
    finish(b,7)
    finish(Game(file,False),8,False)
    g=Game(file,False)
    assert g.next_season==9
    g.start()
    g.close()
    finish(Game(file,False),9)
print('migration, restart, interrupted season, concurrent windows, empty season OK')
