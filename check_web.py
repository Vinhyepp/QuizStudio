from browser_chat import *
from playwright.sync_api import sync_playwright
import queue
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=False,args=['--start-minimized'])
    p=b.new_page()
    session=p.context.new_cdp_session(p)
    wid=session.send('Browser.getWindowForTarget')['windowId']
    session.send('Browser.setWindowBounds',{'windowId':wid,'bounds':{'windowState':'minimized'}})
    assert session.send('Browser.getWindowBounds',{'windowId':wid})['bounds']['windowState']=='minimized'
    p.set_content('<yt-live-chat-item-list-renderer><div id="items"></div></yt-live-chat-item-list-renderer>')
    add="""(id) => document.querySelector('#items').insertAdjacentHTML('beforeend','<yt-live-chat-text-message-renderer id="'+id+'"><span id="author-name">@Mai</span><span id="message">Bút chì</span></yt-live-chat-text-message-renderer>')"""
    p.evaluate(add,'old')
    attach(p)
    p.evaluate(add,'one')
    p.evaluate(add,'one')
    rows=p.evaluate('window.readQuizChat()')
    seen=OrderedDict()
    q=queue.Queue()
    forward(rows,seen,q)
    forward(rows,seen,q)
    assert q.qsize()==2 and q.get()[0]=='history'
    msg=q.get()
    assert msg[0]=='answer'
    b.close()
def check(w):
    assert w.g.bank_file=='quiz-school.txt' and len(w.g.bank)==1000
    assert w.key2.isVisible() and w.onair.isVisible() and not w.demo.isChecked()
    w.voice.setChecked(False)
    from game import Game
    w.g.close()
    w.g=Game(':memory:',False)
    w.g.select_bank('cauhoi-tiep.txt')
    w.feed.events.put(('chat','connected'))
    w.tick()
    w.go.click()
    assert w.g.lobby_until
    w.go.click()
    assert w.g.phase=='countdown'
    w.g.end=time.time()-1
    w.tick()
    w.feed.events.put((*msg[:-1],time.time()))
    w.tick()
    assert w.g.wins=={'web:@mai':10}
    w.close()
    print('Minimized Chrome + fixture + scoring OK')
main(check,':memory:')
