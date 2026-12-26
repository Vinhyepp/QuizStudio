from PySide6.QtWidgets import QApplication
from stage import Stage,Qt
from game import Game
app=QApplication([])
stage=Stage()
for n in (0,1,2,3,4,5,15,21,100):
    g=Game(demo=False)
    g.deck=[('Thiên nhiên','Những viên băng rơi xuống trong cơn dông gọi là mưa gì?',['mưa đá'])]
    g.start()
    for i in range(n):
        name=['@MinhAnh_ThichChoiQuiz','@NguyenHoangThanhTruc2009','@DucHuyTran-r3p','@NganHa'][i] if i<4 else '@Ban'+str(i)
        g.submit(str(i),name,'mưa đá',g.begin+3.2+i*.24)
    g.shop.outfits['0']={'hat':4,'wings':15,'bow':2,'pet':19}
    g.shop.credit('0',1245)
    g.reveal()
    assert len(g.finishers)==n
    for j,age in enumerate([1,g.answer_seconds+.3,g.spotlight_delay()+.8]):
        im=stage.render(g,g.revealed+age)
        if n==15:im.scaledToWidth(720,Qt.SmoothTransformation).save(f'ket-qua-{j}.png')
    print(n,g.spotlight_delay())
    g.close()
