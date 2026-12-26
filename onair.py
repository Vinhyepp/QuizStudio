"""Swap a checked game and renderer between rounds without restarting the encoder."""
import sys,types,time
from game import BASE
from studio import Studio,button

def load(name):
    path=BASE/(name+'.py')
    module=types.ModuleType(name)
    module.__file__=str(path)
    exec(compile(path.read_text('utf-8-sig'),str(path),'exec'),module.__dict__)
    return module

def prepare(game):
    old=sys.modules['cartoons']
    try:
        sys.modules['cartoons']=load('cartoons')
        art=load('stage').Stage()
        logic=load('game')
    finally:
        sys.modules['cartoons']=old
    probe=logic.Game()
    try:
        probe.start()
        probe.submit('0','@demo',probe.question[2][0],time.time())
        art.render(probe)
        probe.reveal()
        art.render(probe)
    finally: probe.close()
    fresh=logic.Game.__new__(logic.Game)
    fresh.__dict__=game.__dict__.copy()
    bank=logic.questions(game.bank_file)
    if bank!=game.bank:
        fresh.bank=bank
        fresh.deck=[q for q in game.deck if q in bank]+[q for q in bank if q not in game.bank]
    art.render(fresh)
    return fresh,art

class PublicStudio(Studio):
    def __init__(self):
        self.pending=False
        super().__init__()
        self.demo.setChecked(False)
        self.g.close()
        self.g=type(self.g)(BASE/'public.sqlite',False)
        self.g.select_bank(self.bank_choice.currentData())
        self.update_rank()
        self.refresh_button=button('Cập nhật sau câu này',self.request_update)
        self.tabs.widget(0).layout().addWidget(self.refresh_button)
        self.tabs.setCurrentIndex(0)
        self.tick()
    def request_update(self):
        self.pending=True
        self.refresh_button.setText('Đang chờ chuyển câu…')
        if self.g.phase=='idle': self.apply_update()
    def apply_update(self):
        self.pending=False
        try:
            self.g,self.stage=prepare(self.g)
            self.refresh_button.setText('Đã cập nhật · Bấm để nạp lại')
            print('Updated',flush=True)
        except Exception as e:
            self.refresh_button.setText('Giữ bản cũ · '+type(e).__name__)
            print('Update rejected',type(e).__name__,flush=True)
    def advance(self):
        if self.g.phase!='open' and self.pending: self.apply_update()
        super().advance()
