from check import *
from onair import prepare
from game import questions
from PySide6.QtCore import Qt
app=QApplication([])
test_game()
test_chat()
g=Game(':memory:',False)
for n in range(25):
    g.join(str(n),f'@NguoiChoi_{n}')
assert g.seats==list(map(str,range(21)))
s=Stage()
g.deck=[('Đuổi hình bắt chữ','Ghép hai hình',['Cá ngựa'])]
g.start(now=100)
g.submit('0','@NguoiChoi_0','xin chào',100.5)
assert not g.sent
g.submit('24','@NguoiChoi_24','ca ngua',104.5)
assert g.seats[0]=='24' and '20' not in g.seats
g.submit('21','@NguoiChoi_21','cá ngựa',102.5)
assert g.wins=={'21':10,'24':7}
assert g.people['24'][1]==7
for n in range(21):g.submit(str(n),'@demo','Cá ngựa',105+n)
assert g.seats[0]=='21' and len(g.seats)==21
assert list(g.wins.values())==[10,7,5,3,2]+[1]*18
assert len(g.wins)==23 and len(g.active)==25
def save(name,now):
    s.render(g,now).scaledToWidth(590,Qt.SmoothTransformation).save(str(BASE/name))
save('board-open.png',130)
g.reveal()
assert len(g.finishers)==23
save('board-end.png',g.end-.5)
save('board-list.png',g.revealed+3)
new,art=prepare(g)
assert new.people==g.people
g.close()
w=Studio()
w.g.close();w.g=Game(':memory:',False)
w.chat_stop=threading.Event()
for e in [('chat','ok'),('history','old','Old','Hi',10),('answer','a','An','👋',11)]:
    w.feed.events.put(e)
w.tick()
assert w.g.seats==['a']
w.g.deck=[('Đuổi hình bắt chữ','Ghép hai hình',['Cá ngựa'])]
w.advance();w.g.end=0;w.advance()
w.feed.events.put(('answer','b','@B','chào',time.time()))
w.tick()
assert w.g.seats==['a','b'] and not w.g.sent
w.feed.events.put(('answer','b','@B','ca ngua',time.time()))
w.tick()
assert w.g.wins=={'b':10}
w.close()
print('OK',len(questions()))
