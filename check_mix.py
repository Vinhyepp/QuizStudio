from game import Game,questions,norm,arrange_seasons,BASE
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
rows=questions('quiz-1000.txt')
assert len(rows)==len({norm(r[1]) for r in rows})==1000
assert len({r[0] for r in rows})==37
for start in range(981):
    ordered=arrange_seasons(rows[start:])
    assert len(ordered)==1000-start
    assert all(len({r[0] for r in ordered[i:i+20]})==20 for i in range(0,len(ordered)-19,20))
with TemporaryDirectory() as d:
    path=Path(d)/'test.sqlite'
    def open_game():
        g=Game(':memory:',False)
        g.select_bank('quiz-1000.txt')
        g.use_fresh_bank(path)
        return g
    g=open_game()
    for _ in range(7):
        assert g.reserve_next()
        g.start()
    g.close()
    g=open_game()
    assert len(g.deck)==993
    assert not set(norm(r[1]) for r in rows[:7]).intersection(norm(r[1]) for r in g.deck)
    for _ in range(20):
        assert g.reserve_next()
        g.start()
        assert not g.reload_seasons()
        g.reveal()
    g.finish_season()
    old=g.deck[:]
    with patch('game.questions',side_effect=ValueError('bad file')):
        try:g.reload_seasons()
        except ValueError:pass
        else:raise AssertionError()
        assert g.deck==old
    with patch('game.questions',return_value=rows[500:520]):
        assert g.reload_seasons() and g.deck[-1]==rows[500]
    assert g.reserve_next()
    g.start()
    assert g.season==2 and g.number==1 and g.question==rows[500]
    g.close()
print('OK 981 offsets, restart, invalid input, swap on season 2')
