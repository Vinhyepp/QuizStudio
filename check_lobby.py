from studio import *
from unittest.mock import patch
from mc_voice import narration
app=QApplication([])
w=Studio()
w.bank_choice.setCurrentIndex(1)
w.voice.setChecked(False)
g=w.g
for i in range(100):
 g.refill()
 assert len(set(q[1] for q in g.deck))==len(g.bank)
 assert [q[0] for q in g.deck[::-1][:5]]==['Từ hai nghĩa','Tục ngữ','Văn học','Đảo từ','Ghép từ']
with patch('time.time',return_value=100): w.wait_for_players()
with patch('time.time',return_value=144.9):
 w.tick()
 assert g.phase=='idle' and g.number==0
 w.submit('u','@Lan','hello',144)
 assert 'u' in g.active
with patch('time.time',return_value=145):
 w.tick()
 assert g.phase=='open' and g.number==1 and g.end==190
 print(narration(g.question))
w.close()
print('Lobby OK')
