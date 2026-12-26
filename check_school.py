from studio import QApplication,Stage,Game
from game import SCHOOL,SLOTS,norm
from banter import reaction
from pathlib import Path
from tempfile import TemporaryDirectory
app=QApplication([])
stage=Stage()
with TemporaryDirectory() as d:
    def create():
        g=Game(':memory:',False)
        g.select_bank(SCHOOL)
        g.use_fresh_bank(Path(d)/'hist.sqlite')
        return g
    g=create()
    assert len(g.deck)==1000
    for i in range(1000):
        if i==27:
            g.close()
            g=create()
            assert g.rounds==7
        assert g.reserve_next()
        g.start()
        assert g.question[0]==SLOTS[i%20] and g.number==i%20+1
        assert g.duration==(60 if g.number==20 else 45)
        if i<20:
            for rank,award in enumerate([10,7,5,3,2,1,1]):
                a=g.question[2][0] if i!=1 else 'hcm'
                assert g.submit(str(rank),'@Ban'+str(rank),a,g.begin+rank+1)==award*(2 if i==19 else 1)
            if i==19:
                stage.render(g,g.begin+5).scaledToWidth(405).save('gold-check.png')
                assert 'mười điểm' not in reaction(g,'first',{})
        g.reveal()
        if i%20==19:
            g.finish_season()
            assert g.end-g.break_start==60
            assert g.reload_seasons()
            if i==19:
                assert g.podium[0][1]==210 and g.correct_count==140 and len(g.season_players)==7
            if i in [19,39,999]:
                for j in range(6):
                    im=stage.render(g,g.break_start+j*10+1)
                    if i==19:im.copy(0,140,1080,470).scaledToWidth(400).save(f'break-{j}.png')
    assert not g.deck
    g.close()
print('50 seasons OK')
