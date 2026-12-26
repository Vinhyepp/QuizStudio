import os,sys,time,threading,queue,random,re
from PySide6.QtCore import Qt,QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QApplication,QWidget,QLabel,QLineEdit,QVBoxLayout,QHBoxLayout,
    QPushButton,QComboBox,QCheckBox,QSpinBox,QTabWidget,QMessageBox,QListWidget,QSizePolicy)
from PySide6.QtMultimedia import QAudioSink,QAudioFormat
from game import Game,BASE,video_id,norm
from stage import Stage
from banter import Banter,reaction
from mc_voice import number_line,prepare,spoken_name,narration,warm_questions,choose_question,ready,INTRO
from media import PROFILES,Feed,encode,chat,GoogleReader

STYLE="""
QWidget{background:#0a1021;color:#eaf1ff;font:14px 'Segoe UI'}
QLabel#title{font:700 24px 'Segoe UI';color:#ffffff}
QLabel#status{font:600 15px 'Segoe UI';color:#61e3d0}
QLabel#soft{color:#a4b7d7;font-size:13px}
QPushButton,QSpinBox,QLineEdit,QListWidget{background:#14223b;border:1px solid #294265;border-radius:7px;padding:8px}
QPushButton{font-weight:600;padding:10px 13px}
QPushButton:hover{background:#203a61}
QPushButton#primary{background:#58e3c4;color:#071e27;border:none}
QPushButton#danger{background:#a03858;border:none}
QPushButton:disabled,QLineEdit:disabled,QCheckBox:disabled{color:#6d829e;background:#111c30}
QTabWidget::pane{border:0}
QTabBar::tab{padding:10px 15px;color:#93aaca;border-bottom:2px solid #203252}
QTabBar::tab:selected{color:white;border-bottom:2px solid #58e3c4}
QListWidget::item{padding:4px}
QCheckBox{spacing:7px;padding:3px}
"""
def label(text,kind=''):
    w=QLabel(text); w.setObjectName(kind); w.setWordWrap(True)
    w.setTextFormat(Qt.PlainText)
    return w
def button(text,fn,kind=''):
    b=QPushButton(text); b.setObjectName(kind); b.clicked.connect(fn); return b
def line(hint,password=False):
    e=QLineEdit(); e.setPlaceholderText(hint)
    if password: e.setEchoMode(QLineEdit.Password)
    return e
def row(panel,*widgets):
    box=QHBoxLayout()
    for w in widgets: box.addWidget(w)
    panel.addLayout(box)

class Studio(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('QuizStudio • Chat trực tiếp')
        self.resize(960,min(800,QApplication.primaryScreen().availableGeometry().height()-60))
        self.setStyleSheet(STYLE)
        self.feed=Feed()
        self.stage=Stage()
        self.g=Game()
        self.output_stop=self.chat_stop=None
        self.chat_ready=False
        self.handles={}
        self.sink=None
        self.g.lobby_until=None
        outer=QHBoxLayout(self); outer.setContentsMargins(18,16,18,16); outer.setSpacing(22)
        self.screen=QLabel()
        self.screen.setAlignment(Qt.AlignCenter)
        self.screen.setMinimumSize(260,460)
        self.screen.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Ignored)
        outer.addWidget(self.screen,10)
        panel=QVBoxLayout()
        panel.setSpacing(10)
        outer.addLayout(panel,11)
        panel.addWidget(label('Đấu trường tri thức','title'))
        self.state=label('','status'); panel.addWidget(self.state)
        self.now=label(''); panel.addWidget(self.now)
        self.duration=QSpinBox(); self.duration.setRange(12,90); self.duration.setValue(45); self.duration.setSuffix(' giây')
        self.auto=QCheckBox('Tự chuyển câu'); self.auto.setChecked(True)
        self.voice=QCheckBox('MC'); self.voice.setChecked(True)
        row(panel,self.duration,self.auto,self.voice)
        self.go=button('Bắt đầu',self.advance,'primary')
        self.halt=button('Về sảnh',self.lobby)
        row(panel,self.go,self.halt)
        self.tabs=QTabWidget()
        panel.addWidget(self.tabs,1)
        def tab(name):
            w=QWidget()
            self.tabs.addTab(w,name)
            layout=QVBoxLayout(w); layout.setContentsMargins(2,14,2,4); layout.setSpacing(9)
            return layout
        play=tab('Trò chơi')
        self.demo=QCheckBox('Chơi thử với 21 người mẫu')
        self.demo.setChecked(True); self.demo.toggled.connect(self.switch)
        self.bank_choice=QComboBox()
        self.bank_choice.addItem('Dễ · 400 câu','cauhoi-de.txt')
        self.bank_choice.addItem('Tổng hợp · 534 câu','cauhoi.txt')
        self.bank_choice.setCurrentIndex(1)
        self.g.select_bank(self.bank_choice.currentData())
        self.bank_choice.currentIndexChanged.connect(lambda _:self.g.select_bank(self.bank_choice.currentData()))
        row(play,self.demo,self.bank_choice)
        self.mc=QComboBox()
        for title,key in [('Hoài My','HoaiMy'),('Nam Minh','NamMinh'),('An · offline','An')]:
            self.mc.addItem(title,key)
        self.names=QComboBox()
        self.names.addItem('Top 3 · cùng giọng MC','online')
        self.names.setToolTip('Khi dùng Hoài My hoặc Nam Minh, tên đọc của top 3 được gửi tới Microsoft.')
        self.names.addItem('Chỉ khen top 1','first')
        self.names.addItem('Top 3 · An trên máy','An')
        self.names.addItem('Tắt xướng tên','off')
        self.sfx=QCheckBox('Hiệu ứng âm thanh')
        self.sfx.setChecked(True)
        self.sfx.toggled.connect(lambda value:setattr(self.feed,'effects_enabled',value))
        row(play,self.mc,self.names)
        self.banter=Banter()
        self.last_reaction={}
        self.planned_reaction=None
        self.talk=QCheckBox('MC trò chuyện')
        self.talk.setChecked(True)
        self.talk.toggled.connect(self.refresh_talk)
        self.mc.currentIndexChanged.connect(self.refresh_talk)
        self.backup=QCheckBox('An dự phòng')
        self.backup.setToolTip('Nếu không tải được câu hỏi, dùng giọng An trên máy cho riêng câu đó.')
        self.backup.toggled.connect(lambda on:setattr(self.feed,'backup',on))
        row(play,self.sfx,self.talk,self.backup)
        self.called=True
        self.speaking_until=0
        self.name=line('Tên'); self.name.setText('Khách')
        self.answer=line('Gõ đáp án thử…')
        self.send=button('Gửi',self.receive)
        self.answer.returnPressed.connect(self.receive)
        row(play,self.name,self.answer,self.send)
        self.log=QListWidget(); play.addWidget(self.log)
        play.addWidget(label('Tối đa 3 lượt/câu, đúng là khóa lượt. Chấp nhận không dấu. Top 5 đúng nhanh nhất nhận 10 / 7 / 5 / 3 / 2 điểm. Từ hạng 6 nhận 1 điểm. Câu 20 có 60 giây và điểm đôi.','soft'))
        play.addWidget(button('Mở bộ câu hỏi',lambda:os.startfile(str(BASE/self.g.bank_file))))
        self.ranks=QListWidget()
        tab('Xếp hạng').addWidget(self.ranks)
        yt=tab('YouTube')
        yt.addWidget(label('Nhận câu trả lời từ chat','status'))
        self.reader=GoogleReader()
        self.video=line('Link live · Để trống để tìm live của kênh mình')
        self.key=line('Để trống để đăng nhập Google hoặc nhập API key',True)
        yt.addWidget(self.video); yt.addWidget(self.key)
        self.connect=button('Kết nối chat',self.toggle_chat)
        self.key.textChanged.connect(self.sync)
        yt.addWidget(self.connect)
        self.chat_label=label('Chưa kết nối','soft'); yt.addWidget(self.chat_label)
        self.counter=label('Tin cũ chỉ để xem. Tin mới chỉ tính điểm khi mở câu.','soft')
        yt.addWidget(self.counter)
        self.chat_list=QListWidget()
        self.chat_list.setMinimumHeight(115)
        self.chat_list.setWordWrap(True)
        yt.addWidget(self.chat_list,1)
        self.chat_count=0
        yt=tab('Phát sóng')
        yt.addWidget(label('Phát bằng RTMPS','status'))
        self.key2=line('Stream key của YouTube Studio',True)
        yt.addWidget(self.key2)
        self.onair=button('Phát lên YouTube',lambda:self.output(True),'danger')
        yt.addWidget(self.onair)
        yt.addWidget(label('Tắt Chơi thử tại sảnh trước khi kết nối. Khóa chỉ dùng trong phiên này. Phát đến máy chủ chính của YouTube.','soft'))
        yt.addStretch()
        self.quality=QComboBox()
        for key,(title,width,height,rate,peak) in PROFILES.items():
            self.quality.addItem(f'{title}   ·   {width} × {height}   ·   {rate} kb/s',key)
        self.quality.setToolTip('Bitrate video. Âm thanh thêm 128 kb/s. Chọn trước khi phát.')
        row(panel,label('Live 30 FPS','soft'),self.quality)
        self.output_label=label('Xem trước  •  MP4 1080 × 1920','soft')
        self.stream_alarm=False
        self.output_label.setWordWrap(True)
        panel.addWidget(self.output_label)
        self.record=button('Ghi MP4',lambda:self.output(False))
        self.stop=button('Dừng ghi / phát',self.stop_output)
        self.listen=QCheckBox('Nghe thử')
        self.music=QCheckBox('Nhạc nền')
        self.music.setChecked(True)
        self.music.toggled.connect(lambda value:setattr(self.feed,'music',value))
        row(panel,self.record,self.stop,self.music,self.listen)
        self.listen.toggled.connect(self.monitor)
        self.voice.toggled.connect(self.voice_toggle)
        quiz=tab('Đề thi')
        self.quiz_find=line('Tìm câu hỏi hoặc chủ đề…')
        self.quiz_answers=QCheckBox('Hiện đáp án')
        self.quiz_all=QCheckBox('Cả bộ đề')
        row(quiz,self.quiz_find,self.quiz_answers,self.quiz_all)
        self.quiz_count=label('','soft')
        quiz.addWidget(self.quiz_count)
        self.quiz_list=QListWidget()
        self.quiz_list.setWordWrap(True)
        self.quiz_list.setTextElideMode(Qt.ElideNone)
        self.quiz_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.quiz_list.setSpacing(3)
        quiz.addWidget(self.quiz_list,1)
        quiz.addWidget(label('Chat  •  !nam   !nữ   !da 1–6   !reset\n!tóc 1–8  •  nhọn, hai bên, mũ, xoăn, búi, tai nghe, dài, ngắn','soft'))
        self.quiz_key=None
        self.timer=QTimer(self); self.timer.timeout.connect(self.tick); self.timer.setTimerType(Qt.PreciseTimer); self.timer.start(33)
        self.update_rank(); self.sync(); self.tick()
    def show_questions(self):
        if not self.quiz_list.isVisible():return
        g=self.g
        query=norm(self.quiz_find.text())
        all_rows=self.quiz_all.isChecked()
        answers=self.quiz_answers.isChecked()
        key=(id(g),id(g.bank),len(g.deck),g.phase,g.rounds,query,all_rows,answers)
        if key==self.quiz_key:return
        self.quiz_key=key
        current=g.phase in ('open','result')
        if all_rows:
            from game import questions
            try:rows=questions(g.bank_file)
            except (ValueError,OSError):rows=g.bank
        else:
            rows=([g.question] if current else [])+list(reversed(g.deck))
            if not rows and not getattr(g,'unique_session',False):rows=g.bank
        lines=[]
        for i,(cat,prompt,keys) in enumerate(rows):
            if query not in norm(cat+prompt):continue
            n=g.rounds-int(current)+i
            prefix=str(i+1) if all_rows else f'Mùa {g.season_base+n//20} · Câu {n%20+1}'
            if not all_rows and i==0:prefix=('ĐANG MỞ' if g.phase=='open' else 'KẾT QUẢ' if current else 'SẮP TỚI')+'   '+prefix
            lines.append(prefix+'  •  '+cat+'\n'+prompt+('\n✓  '+' / '.join(keys) if answers else ''))
        self.quiz_list.clear()
        self.quiz_list.addItems(lines)
        self.quiz_count.setText(f'{len(lines)} câu  •  Chỉ hiển thị tại máy, không lên sóng')

    def monitor(self,on):
        if self.sink:
            self.sink.stop(); self.sink.deleteLater(); self.sink=None
        if on:
            fmt=QAudioFormat(); fmt.setSampleRate(48000); fmt.setChannelCount(1); fmt.setSampleFormat(QAudioFormat.Int16)
            self.sink=QAudioSink(fmt,self)
            self.sink.setBufferSize(48000)
            self.device=self.sink.start()
            self.monitor_origin=time.monotonic()
            self.monitor_pos=0
    def refresh_talk(self,*_):
        g=self.g
        lobby=g.phase=='idle' and getattr(g,'lobby_until',None)
        enabled=self.voice.isChecked() and self.talk.isChecked() and (lobby or g.phase=='open')
        self.banter.begin(self.mc.currentData() if enabled else None,bool(lobby))
    def voice_toggle(self,on):
        self.refresh_talk()
        if not on: self.feed.say('')
    def say(self,t,voice=None):
        self.voice.setText('MC')
        self.speaking_until=0
        self.retry_praise=None
        self.feed.reading_question=self.g.phase=='open'
        self.feed.say(t if self.voice.isChecked() else '',voice or self.mc.currentData())
    def sync(self):
        idle=self.g.phase=='idle'
        free=self.output_stop is None
        real=not self.g.demo
        self.bank_choice.setEnabled(not getattr(self.g,'unique_session',False) and idle and not getattr(self.g,'lobby_until',None))
        self.demo.setEnabled(idle and free and not self.chat_stop)
        self.duration.setEnabled(self.g.phase!='open')
        self.connect.setEnabled(real)
        self.connect.setText('Ngắt chat' if self.chat_stop else ('Đăng nhập Google và đọc chat' if not self.key.text().strip() and not self.reader.creds else 'Kết nối chat'))
        self.quality.setEnabled(free)
        self.record.setEnabled(free)
        self.stop.setEnabled(not free)
        self.onair.setEnabled(free and real)
        self.halt.setEnabled(not idle)
        self.go.setEnabled(self.g.phase!='countdown')
        self.go.setText({'countdown':'Chuẩn bị…','idle':'Bắt đầu','open':'Chốt đáp án','result':'Tổng kết mùa' if self.g.number==20 else 'Câu tiếp theo','summary':'Mùa tiếp theo'}[self.g.phase])
        for w in (self.send,self.name,self.answer): w.setEnabled(self.g.demo and self.g.phase=='open')
    def switch(self,demo):
        self.g.close()
        self.g=Game(':memory:' if demo else BASE/'xephang.sqlite',demo)
        self.g.select_bank(self.bank_choice.currentData())
        self.log.clear(); self.update_rank(); self.sync()
    def update_rank(self):
        self.ranks.clear()
        for i,uid in enumerate(self.g.rank(),1):
            name=self.g.people[uid][0]
            score=self.g.points(uid)
            self.ranks.addItem(f'{i:02}     {name}    ·    {score} điểm')
    def lobby(self):
        self.feed.cues=()
        self.g.shop.settle(self.g)
        self.g.phase='idle'
        self.say('')
        self.sync()
    def wait_for_players(self):
        g=self.g
        if g.phase!='idle': return
        if not g.deck and getattr(g,'unique_session',False):return
        if not g.deck: g.refill()
        g.lobby_until=time.time()+45
        if self.voice.isChecked():
            prepare(number_line(g.rounds%20+1),self.mc.currentData(),True)
            self.say('Chào mừng đến với Đấu trường Tri thức! Các bạn đã sẵn sàng chưa?')
            prepare('Mình cùng khởi động nhé! '+narration(g.deck[-1]),self.mc.currentData(),True)
            warm_questions(g.deck,self.mc.currentData())
            prepare('Đáp án là '+g.deck[-1][2][0],self.mc.currentData(),True)
        self.bank_choice.setEnabled(False)
        self.refresh_talk()
        self.go.setText('Bắt đầu ngay')
    def advance(self):
        self.g.lobby_until=None
        self.feed.cues=()
        g=self.g
        if g.phase=='open':
            g.reveal(grace=5 if self.chat_ready and time.time()>=g.end else 0)
            self.feed.cue("reveal")
            self.winner_played=False
            self.called=False
            self.say('Đáp án là '+g.question[2][0])
            self.planned_reaction=None
            if not g.finishers and self.voice.isChecked() and self.talk.isChecked():
                planned=self.last_reaction.copy()
                text=reaction(g,'off',planned)
                self.planned_reaction=((bool(g.sent),bool(g.near)),text,planned)
                prepare(text,self.mc.currentData())
        elif g.phase=='result' and g.number==20:
            g.finish_season()
            if getattr(g,'unique_session',False) and g.bank_file in ('quiz-1000.txt','quiz-school.txt'):
                try:
                    if g.reload_seasons() and g.deck and self.voice.isChecked():
                        warm_questions(g.deck,self.mc.currentData())
                except (OSError,ValueError) as exc:
                    self.chat_label.setText('Giữ đề hiện tại · Không nạp được đề mới: '+str(exc)[:90])
            self.break_lines=[
                '',
                f'Mùa này có {len(g.season_players)} bạn thử sức, với {g.correct_count} lượt trả lời đúng.' if g.season_players else 'Gõ đáp án vào chat để lên bục nhé. Mỗi câu bạn có ba lần thử.',
                'Cùng nhìn lại những gương mặt đã giành cúp nhé!' if g.champions else 'Bạn muốn đổi kiểu tóc? Gõ dấu chấm than, chữ tóc và số từ một đến tám nhé.',
                'Một phút mua sắm bắt đầu! Gõ kho đồ để xem nhân vật và những món bạn đã có nhé.',
                'Gõ mua, cách ra rồi nhập mã số. Món mới sẽ được mặc ngay!',
                'Muốn thay đồ đã có, gõ mặc và mã số nhé.',
                'Gõ điểm danh để nhận hai mươi xu mỗi ngày. Gõ xu để xem số dư.',
                'Kho nhiều trang thì gõ kho đồ lần nữa để xem tiếp nhé.',
                'Còn mười giây mua sắm. Gõ tháo và mã số để cất từng món nhé!',
                f'Mười giây nữa vào mùa {g.season+1}. Sẵn sàng với câu địa lý đầu tiên chưa nào?' if g.deck else 'Cảm ơn cả nhà đã cùng chơi đến hết bộ câu hỏi!'
            ]
            self.feed.cue('win' if g.champion else 'reveal')
            self.log.clear()
            for season,name,points in g.champions:
                self.log.addItem(f'Mùa {season}   ·   {name}   ·   {points} điểm')
            mode=self.names.currentData()
            if not g.deck and getattr(g,'unique_session',False):
                self.say('Đã đến cuối bộ đề. Cùng xem bảng tổng kết mùa cuối nhé!')
            elif g.champion and mode!='off':
                season,name,points=g.champion
                self.say(f'Chúc mừng {spoken_name(name)}, quán quân mùa {season} với {points} điểm! Mùa tới, ai sẽ giành ngôi đầu nào?', 'An' if mode=='An' else self.mc.currentData())
            else:
                self.say(f'Mùa {g.season} đã khép lại. Mình cùng xem kết quả nhé!')
        else:
            if not g.deck and getattr(g,'unique_session',False):
                self.auto.setChecked(False)
                self.output_label.setText('Đã hết câu mới · Không tự phát lại')
                return
            if not g.deck:g.refill()
            if g.phase!='countdown':
                g.phase='countdown'
                g.end=time.time()+3
                if self.voice.isChecked():
                    prepare(number_line(g.rounds%20+1),self.mc.currentData(),True)
                    prepare(narration(g.deck[-1]),self.mc.currentData(),True)
                self.say(number_line(g.rounds%20+1))
                self.refresh_talk()
                self.sync()
                return
            if time.time()<g.end:return
            if self.voice.isChecked() and g.bank_file not in ('quiz-1000.txt','quiz-school.txt'):choose_question(g.deck,self.mc.currentData(),not g.rounds)
            if getattr(g,'unique_session',False) and not g.reserve_next():
                self.auto.setChecked(False)
                self.output_label.setText('Đã hết câu mới · Không tự phát lại')
                return
            g.start(self.duration.value())
            self.update_rank()
            self.feed.cue("clock",g.duration-10)
            self.log.clear()
            prompt=narration(g.question)
            if g.rounds==1 and (ready(INTRO+prompt,self.mc.currentData()) or not ready(prompt,self.mc.currentData())):
                prompt=INTRO+prompt
            self.feed.question_wait=min(12,max(3,g.duration-9))
            self.say(prompt)
            if self.voice.isChecked():
                prepare(number_line(g.number%20+1),self.mc.currentData(),True)
                prepare('Đáp án là '+g.question[2][0],self.mc.currentData(),True)
                warm_questions(g.deck,self.mc.currentData())
        self.refresh_talk()
        self.sync()
    def receive(self):
        n=self.name.text().strip() or 'Khách'
        self.submit('local:'+n.casefold(),n,self.answer.text(),time.time())
        self.answer.clear()
    def submit(self,uid,name,body,stamp):
        new=uid not in self.g.active
        points=self.g.submit(uid,name,body,stamp)
        if uid in self.g.seats and self.g.phase!='result':
            if points is not None: self.feed.cue('pop')
            elif new: self.feed.cue('join')
        if new and points is None: self.update_rank()
        if points is not None:
            if points:
                self.log.clear()
                for k in self.g.finishers[:100]:
                    self.log.addItem(f'{self.g.people[k][0][:28]}   ·   {self.g.times[k]:.2f} s   ·   +{self.g.wins[k]}')
            else: self.log.insertItem(0,f'{name[:28]}    ·    Sai lượt {self.g.attempts[uid]}/3')
            if self.log.count()>100: self.log.takeItem(100)
            self.update_rank()
        elif uid.startswith('local:'): self.log.insertItem(0,'Đã đúng, hết lượt, hết giờ hoặc tin không tính điểm.')
    def toggle_chat(self):
        if self.chat_stop:
            self.chat_stop.set(); self.chat_ready=False
            self.chat_label.setText('Đang ngắt…'); return
        key=self.key.text().strip() or self.reader
        try: vid=video_id(self.video.text()) if self.video.text().strip() or isinstance(key,str) else ''
        except ValueError as e: self.chat_label.setText(str(e)); return
        self.handles.clear()
        self.chat_list.clear()
        self.chat_count=0
        self.counter.setText('Đang chờ dữ liệu…')
        self.chat_stop=threading.Event()
        self.chat_label.setText('Chọn kênh trong trình duyệt · Chỉ đọc YouTube' if key is self.reader and not self.reader.creds else 'Đang kết nối…')
        if getattr(self.g,'unique_session',False):
            from browser_chat import web_chat
            threading.Thread(target=web_chat,args=(vid,self.chat_stop,self.feed.events),daemon=True).start()
        else:
            threading.Thread(target=chat,args=(vid,key,self.chat_stop,self.feed.events),daemon=True).start()
        self.sync()
    def output(self,live):
        if self.output_stop: return
        if live:
            key=self.key2.text().strip()
            if not re.fullmatch('[a-zA-Z0-9_-]{8,128}',key): self.output_label.setText('Kiểm tra Stream key'); return
            if self.g.demo: return
            if QMessageBox.question(self,'Xác nhận phát','Gửi hình và tiếng đến YouTube ngay? Kênh có thể tự lên sóng.',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes: return
            target='rtmps://a.rtmps.youtube.com:443/live2/'+key
        else:
            target=str(BASE/('Quiz-'+time.strftime('%Y%m%d-%H%M%S')+f'-{time.time_ns()%100000}.mp4'))
        self.stream_alarm=False
        self.output_label.setStyleSheet('')
        self.feed.profile=self.quality.currentData() if live else 'hd'
        self.stage.live_width=PROFILES[self.feed.profile][1]
        self.output_stop=threading.Event()
        self.output_label.setText('Đang khởi tạo…')
        threading.Thread(target=encode,args=(self.feed,target,self.output_stop,live)).start()
        self.sync()
    def stop_output(self):
        if self.output_stop: self.output_stop.set(); self.output_label.setText('Đang kết thúc…')
    def tick(self):
        now=time.time(); g=self.g
        while not self.feed.events.empty():
            kind,*args=self.feed.events.get()
            if kind=='audio' and args[0]==self.feed.voice_id:
                self.feed.voice_pending=None
                self.feed.audio=(time.monotonic(),args[1])
                self.speaking_until=now+len(args[1])/48000+.25
                if g.phase in ('result','summary'): g.end=max(g.end,self.speaking_until)
            elif kind=='backup' and args[0]==self.feed.voice_id:
                self.voice.setText('MC (An)')
            elif kind=='voice_error' and args[0]==self.feed.voice_id:
                self.feed.voice_pending=None
                retry=getattr(self,'retry_praise',None)
                if retry and g.phase=='result' and self.names.currentData()!='off' and self.voice.isChecked():
                    self.say(retry,'An' if self.names.currentData()=='An' else self.mc.currentData())
                    g.end=max(g.end,now+4)
                else:
                    self.voice.setText('MC (lỗi đọc)')
            elif kind=='poll' and self.chat_ready:
                self.counter.setText(f"{self.chat_count} tin mới   •   Kiểm tra lúc {time.strftime('%H:%M:%S',time.localtime(args[0]))}")
            elif kind in ('history','answer') and self.chat_ready and not g.demo:
                uid,name,body,stamp=args
                name=self.handles.get(uid,name)
                clock=time.strftime('%H:%M:%S',time.localtime(stamp))
                prefix='Cũ' if kind=='history' else f'{max(0,now-stamp):.1f}s'
                self.chat_list.insertItem(0,'')
                item=self.chat_list.item(0)
                item.setData(Qt.UserRole,(uid,clock,prefix,body))
                item.setText(f'{clock}  ·  {prefix}  ·  {name}   {body}')
                if self.chat_list.count()>100: self.chat_list.takeItem(100)
                if kind=='answer':
                    self.chat_count+=1
                    self.submit(uid,name,body,stamp)
            elif kind=='handles' and self.chat_ready and self.chat_stop is args[0] and not g.demo:
                self.handles.update(args[1])
                for i in range(self.chat_list.count()):
                    item=self.chat_list.item(i)
                    uid,clock,prefix,body=item.data(Qt.UserRole)
                    if uid in args[1]: item.setText(f'{clock}  ·  {prefix}  ·  {args[1][uid]}   {body}')
                for uid,handle in args[1].items(): g.identify(uid,handle)
                self.update_rank()
            elif kind=='web_retry':
                self.chat_ready=False
                self.chat_label.setText(args[0])
                self.sync()
            elif kind in ('chat','chatend'):
                self.chat_ready=kind=='chat'
                if not self.chat_ready: self.chat_stop=None
                self.chat_label.setText(args[0]); self.sync()
            elif kind in ('done','output','notice','healthy','outage','failed'):
                if kind in ('outage','failed'):
                    if not self.stream_alarm: QApplication.beep()
                    self.stream_alarm=True
                    self.output_label.setStyleSheet('QLabel#soft{background:#a82240;color:white;font-weight:bold;padding:5px}')
                elif kind in ('healthy','done'):
                    self.stream_alarm=False
                    self.output_label.setStyleSheet('QLabel#soft{color:#61e3d0}' if kind=='healthy' else '')
                elif self.stream_alarm:
                    continue
                self.output_label.setText(args[0])
                if kind in ('done','failed'):
                    self.stage.live_width=1080
                    self.output_stop=None
                    self.sync()
        if self.sink and self.device:
            target=int((time.monotonic()-self.monitor_origin)*48000)+3200
            self.monitor_pos=max(self.monitor_pos,target-8000)
            count=min(self.sink.bytesFree()//2,target-self.monitor_pos)
            if count>0:
                chunk=self.feed.mix(self.monitor_origin,self.monitor_pos,count)
                self.monitor_pos+=max(0,self.device.write(chunk.tobytes()))//2
        if g.phase=='countdown' and now>=g.end:self.advance()
        if g.phase=='idle' and getattr(g,'lobby_until',None) and now>=g.lobby_until:
            self.advance()
        if g.phase=='open':
            while g.bots and g.bots[0][0]<=now:
                stamp,k=g.bots.pop(0)
                self.submit(k,g.people[k][0],g.question[2][0] if random.random()<.7 else 'bỏ qua',stamp)
            if now>=g.end: self.advance()
        elif g.phase=='result':
            if now>=g.cutoff+g.grace:g.shop.settle(g)
            if g.finishers and not getattr(self,'winner_played',False) and now>=g.revealed+g.spotlight_delay():
                self.winner_played=True
                self.feed.cue('win')
            if not self.called and self.feed.voice_pending is None and now>=max(g.revealed+g.spotlight_delay(),self.speaking_until):
                self.called=True
                mode=self.names.currentData()
                if self.voice.isChecked():
                    text=''
                    if g.finishers and mode!='off':
                        text=reaction(g,mode,self.last_reaction)
                    elif self.talk.isChecked():
                        plan=self.planned_reaction
                        if not g.finishers and plan and plan[0]==(bool(g.sent),bool(g.near)):
                            _,text,self.last_reaction=plan
                        else:
                            text=reaction(g,mode,self.last_reaction)
                    if text:
                        local_names=bool(g.finishers) and mode=='An'
                        self.say(text,'An' if local_names else self.mc.currentData())
                        if g.finishers and mode!='off':
                            winner=spoken_name(g.people[g.finishers[0]][0])
                            self.retry_praise=random.choice(('Về nhất là {0}! Chúc mừng bạn nhé!', 'Hoan hô {0}, nhanh nhất câu này!', '{0} về nhất rồi! Quá xuất sắc!')).format(winner)
                        g.end=max(g.end,now+4)
            if self.auto.isChecked() and now>=g.end and self.feed.voice_pending is None: self.advance()
        elif g.phase=='summary':
            part=min(9,int((now-g.break_start)//10))
            if part>g.break_part and self.feed.voice_pending is None and now>=self.speaking_until:
                g.break_part=part
                if self.talk.isChecked() and now<g.break_start+part*10+3:
                    self.say(self.break_lines[part])
            if self.auto.isChecked() and now>=g.end and self.feed.voice_pending is None:self.advance()
        if self.feed.voice_pending is None and self.voice.isChecked() and self.talk.isChecked():
            aside=self.banter.take(g,now,self.speaking_until)
            if aside is not None:
                self.feed.voice_id+=1
                self.feed.audio=(time.monotonic(),aside)
                self.speaking_until=now+len(aside)/48000+.25
        self.show_questions()
        status={'countdown':'Chuẩn bị','open':'Nhận đáp án','idle':'Sảnh chờ','result':'Công bố đáp án','summary':'Tổng kết mùa'}[g.phase]
        self.state.setText(('THỬ' if g.demo else ('CHAT ĐÃ BẬT' if self.chat_ready else 'CHƯA CÓ CHAT'))+'   /   '+status)
        self.now.setText(f'{len(g.bank)} câu hỏi   •   {len(g.active)} người chơi' if g.phase=='idle' else f'Mùa {g.season} · Câu {g.number}/20   •   {g.question[0]}   •   {len(g.wins)}/{len(g.sent)} đúng')
        if g.phase=='countdown':self.now.setText(f'Mùa {g.next_season} · Câu {g.rounds%20+1}/20')
        image=self.stage.render(g,now)
        self.feed.picture=image
        if self.isMinimized():return
        ratio=self.screen.devicePixelRatioF()
        pix=QPixmap.fromImage(image).scaled(self.screen.size()*ratio,Qt.KeepAspectRatio,Qt.SmoothTransformation)
        pix.setDevicePixelRatio(ratio)
        self.screen.setPixmap(pix)
    def closeEvent(self,e):
        if self.output_stop:
            self.stop_output(); e.ignore(); QTimer.singleShot(400,self.close); return
        if self.chat_stop: self.chat_stop.set()
        self.timer.stop(); self.g.close(); e.accept()

if __name__=='__main__':
    app=QApplication(sys.argv)
    try:
        w=Studio()
    except (ValueError,OSError) as e:
        QMessageBox.critical(None,'Kiểm tra dữ liệu',str(e))
        sys.exit(1)
    w.show()
    if '--youtube' in sys.argv:
        w.demo.setChecked(False)
        w.tabs.setCurrentIndex(2)
        QTimer.singleShot(500,w.toggle_chat)
    sys.exit(app.exec())

