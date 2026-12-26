"""Read only the public, rendered YouTube chat in an isolated Chrome session."""
import time,threading,re
from collections import OrderedDict

OBSERVE=r"""() => {
 const list=document.querySelector('yt-live-chat-item-list-renderer #items');
 if(!list) return false;
 const queue=[], seen=new WeakSet();
 const scan=(history)=>{
   for(const row of list.querySelectorAll('yt-live-chat-text-message-renderer')){
     if(seen.has(row)) continue;
     const name=row.querySelector('#author-name')?.textContent.trim();
     const body=row.querySelector('#message')?.textContent.trim();
     if(!name || !body || row.hasAttribute('is-deleted')) continue;
     seen.add(row);
     const href=row.querySelector('a[href*="/channel/"]')?.getAttribute('href')||'';
     const channel=href.match(/^\/channel\/(UC[\w-]{22})$/)?.[1]||'';
     queue.push([row.id,channel,name,body,Date.now()/1000,history]);
   }
 };
 scan(true);
 const observer=new MutationObserver(()=>scan(false));
 observer.observe(list,{childList:true,subtree:true,characterData:true});
 window.readQuizChat=()=>{
   if(!list.isConnected || !navigator.onLine) return null;
   return queue.splice(0);
 };
 return true;
}"""

def attach(page):
    page.wait_for_function('''() => document.querySelector('yt-live-chat-item-list-renderer #items') ||
        /chat is disabled|sign in to confirm|chat is unavailable/i.test(document.body.innerText)''',timeout=14000)
    if not page.locator('yt-live-chat-item-list-renderer #items').count():
        raise ValueError('Chat chưa khả dụng. Kiểm tra link và bật chat trong Studio')
    menu=page.locator('yt-live-chat-header-renderer #view-selector #label-text').filter(visible=True).first
    if menu.count() and re.search('top chat|hàng đầu',menu.inner_text(),re.I):
        from playwright.sync_api import TimeoutError as BrowserTimeout
        try:
            menu.click(timeout=2500)
            option=page.get_by_text(re.compile(r'^\s*(Live chat|Trò chuyện trực tiếp|Tin nhắn trực tiếp)\s*$',re.I)).filter(visible=True).first
            option.click(timeout=3500)
        except BrowserTimeout:
            page.keyboard.press('Escape')
    page.wait_for_timeout(1800)
    if not page.evaluate(OBSERVE):raise RuntimeError('Chat missing')
    return menu.inner_text(timeout=1200).strip() if menu.count() else 'Chrome'

def forward(rows,seen,events):
    for mid,channel,name,body,stamp,history in rows:
        if mid:
            if mid in seen: continue
            seen[mid]=True
            if len(seen)>20000:seen.popitem(last=False)
        uid=channel or 'web:'+name.casefold()
        events.put(('history' if history else 'answer',uid,name,body,stamp))

def web_chat(vid,stop,events):
    from playwright.sync_api import sync_playwright
    seen=OrderedDict()
    delay=3
    try:
        with sync_playwright() as pw:
            browser=page=None
            while not stop.is_set():
                try:
                    if not browser or not browser.is_connected() or not page or page.is_closed():
                        if browser and browser.is_connected():browser.close()
                        page=None
                        browser=pw.chromium.launch(channel='chrome',headless=False,args=['--start-minimized'],timeout=12000)
                        page=browser.new_page(locale='en-US')
                        session=page.context.new_cdp_session(page)
                        wid=session.send('Browser.getWindowForTarget')['windowId']
                        session.send('Browser.setWindowBounds',{'windowId':wid,'bounds':{'windowState':'minimized'}})
                    page.goto('https://www.youtube.com/live_chat?is_popout=1&v='+vid+'&hl=en',wait_until='domcontentloaded',timeout=20000)
                    mode=attach(page)
                    if stop.is_set(): break
                    events.put(('chat',f'Chrome · {mode} · Chấm theo giờ nhận trên máy'))
                    delay=3
                    last=0
                    while not stop.is_set():
                        rows=page.evaluate('() => window.readQuizChat()')
                        if rows is None:raise RuntimeError('Disconnected')
                        forward(rows,seen,events)
                        if time.monotonic()-last>=2:
                            last=time.monotonic()
                            events.put(('poll',time.time()))
                        if stop.wait(.2):break
                except Exception as exc:
                    if not stop.is_set():
                        reason=str(exc) if type(exc)==ValueError else 'Chưa đọc được chat ('+type(exc).__name__+')'
                        events.put(('web_retry',f'{reason} · Thử lại sau {delay}s'))
                if stop.wait(delay):break
                delay=min(30,delay*2)
            if browser and browser.is_connected():browser.close()
    finally:
        events.put(('chatend','Đã đóng Chrome đọc chat'))

def main(test=None,history=None):
    from studio import Studio,QApplication,QMessageBox,button,label,Game,BASE,video_id
    class WebStudio(Studio):
        def __init__(self):
            super().__init__()
            self.demo.setChecked(False)
            self.demo.hide()
            self.g.close()
            self.g=Game(BASE/'web-live.sqlite',False)
            self.bank_choice.addItem('Tổng hợp · 20 chủ đề','quiz-school.txt')
            self.bank_choice.setCurrentIndex(self.bank_choice.count()-1)
            self.g.use_fresh_bank(history or BASE/'question-history.sqlite')
            self.update_rank()
            self.setWindowTitle(f'QuizStudio • 20 chủ đề • {len(self.g.bank)} câu mới')
            self.tabs.setTabVisible(3,False)
            self.tabs.setCurrentIndex(2)
            layout=self.tabs.widget(2).layout()
            layout.itemAt(0).widget().setText('YouTube Studio · Kiểm tra kênh và chế độ hiển thị')
            self.key.hide()
            self.video.setPlaceholderText('Link xem live từ nút Chia sẻ trên YouTube')
            layout.insertWidget(2,self.key2)
            self.key2.setPlaceholderText('Stream Key · chỉ dùng trong phiên này')
            self.key2.show()
            self.connect.setText('Thử kết nối chat')
            layout.insertWidget(5,self.onair)
            self.onair.show()
            self.onair.setText('Gửi video và mở chat')
            self.go.clicked.disconnect()
            self.go.clicked.connect(self.play)
            self.sync()
        def play(self):
            if self.g.phase!='idle' or getattr(self.g,'lobby_until',None):
                self.advance()
            elif self.chat_ready:
                self.wait_for_players()
            else:
                self.chat_label.setText('Chờ chat kết nối trước khi mở câu.')
        def sync(self):
            super().sync()
            self.connect.setText('Ngắt Chrome' if self.chat_stop else 'Thử kết nối chat')
            self.video.setReadOnly(bool(self.chat_stop or self.output_stop))
            self.key2.setEnabled(not self.output_stop)
            if self.g.phase=='idle':
                if getattr(self.g,'unique_session',False) and not self.g.deck:
                    self.go.setText('Đã hết câu mới')
                    self.go.setEnabled(False)
                    self.onair.setEnabled(False)
                    return
                self.go.setText('Bắt đầu ngay' if getattr(self.g,'lobby_until',None) else 'Mở sảnh 45 giây')
        def toggle_chat(self):
            if self.chat_stop:
                self.chat_stop.set()
                self.chat_ready=False
                self.chat_label.setText('Đang đóng Chrome…')
                return
            try: vid=video_id(self.video.text())
            except ValueError as exc:
                self.chat_label.setText(str(exc))
                return
            self.chat_list.clear()
            self.chat_count=0
            self.chat_stop=threading.Event()
            self.chat_label.setText('Đang mở Chrome thu nhỏ…')
            self.worker=threading.Thread(target=web_chat,args=(vid,self.chat_stop,self.feed.events),daemon=True)
            self.worker.start()
            self.sync()
        def output(self,live):
            if live:
                try: video_id(self.video.text())
                except ValueError as exc:
                    self.chat_label.setText(str(exc))
                    return
            super().output(live)
            if live and self.output_stop:
                self.key2.clear()
                if not self.chat_stop:self.toggle_chat()
        def stop_output(self):
            super().stop_output()
            if self.chat_stop:self.chat_stop.set()
            self.g.lobby_until=None
            self.lobby()
        def closeEvent(self,event):
            if not self.output_stop and self.chat_stop:
                from PySide6.QtCore import QTimer
                self.chat_stop.set()
                if self.worker.is_alive():
                    event.ignore()
                    QTimer.singleShot(200,self.close)
                    return
            super().closeEvent(event)
    app=QApplication([])
    w=WebStudio()
    w.show()
    if test: return test(w)
    return app.exec()

if __name__=='__main__':
    raise SystemExit(main())
