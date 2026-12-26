import re
from functools import lru_cache
from PySide6.QtCore import Qt,QRectF
from PySide6.QtGui import QFontMetricsF

UNITS={'km/h','m/s','km','m','cm','mm','m²','cm²','kg','lít','giờ','phút','giây','ngày','tuổi','độ','nghìn','đồng','trang','viên','tiếng','điểm','lần','năm','tháng','người','chiếc'}
WEAK={'và','của','là','với','một','từ','khi','tại','để','đến','hay','hoặc','trong','về','cho','có','thì','đã','mấy','bao','những','các','bằng','mỗi','sau','trước','hỏi'}
PAIRS=set('bao_nhiêu thời_gian tốc_độ quãng_đường chia_hết cùng_nhau hình_vuông hình_chữ chữ_nhật sắp_xếp tiếp_theo đầu_tiên cuối_cùng chữ_số trung_bình tổng_cộng tất_cả thứ_hai thứ_nhất câu_quen quen_thuộc diện_tích chu_vi sau_đó chuyến_đi số_nào số_đó số_ấy tìm_số tên_gì mấy_giờ mấy_phút mấy_giây mấy_tuổi bao_giờ mỗi_người cách_nhau giờ_thực lớn_nhất nhỏ_nhất'.split())

def chunks(prompt):
    out=[]
    for word in prompt.split():
        prev=out[-1].split()[-1] if out else ''
        unit=word.rstrip('.,?:;!)').lower()
        if (prev and ((re.fullmatch(r'[(]?\d+(?:[.,/]\d+)?',prev) and unit in UNITS)
                      or word in ('·','/',':','×','−','+','=')
                      or prev in ('×','−','+','=',':') or word[:1] in '.,?!;')):
            out[-1]+=' '+word
        else: out.append(word)
    return out

@lru_cache(768)
def layout(prompt,font):
    words=chunks(prompt)
    n=len(words)
    best=None
    for size in range(60,15,-1):
        fm=QFontMetricsF(font(size))
        h=fm.height()+1
        maxlines=int(222/h)
        widths=[fm.horizontalAdvance(w) for w in words]
        gap=fm.horizontalAdvance(' ')
        total=sum(widths)+gap*(n-1)
        if total>maxlines*934+(maxlines-1)*gap: continue
        for count in range(1,maxlines+1):
            if total>count*934+(count-1)*gap: continue
            target=total/count
            states={0:(0,())}
            for row in range(count):
                new={}
                for i,(cost,lines) in states.items():
                    width=-gap
                    for j in range(i+1,n+1):
                        width+=gap+widths[j-1]
                        if width>934: break
                        if (row==count-1)!=(j==n): continue
                        prev=words[j-1].split()[-1].lower()
                        penalty=30*((width-target)/max(target,1))**2
                        if j<n:
                            after=words[j].split()[0].lower().rstrip('?!.,')
                            if prev.endswith(('.','?',':','!')): penalty-=10
                            elif prev.endswith((',', ';')): penalty-=6
                            if prev in WEAK or prev+'_'+after in PAIRS: penalty+=14
                            if prev in ('·','/'): penalty+=6
                            if after in ('·','/'): penalty+=12
                            if after.startswith('('): penalty+=4
                        if width<target*.48: penalty+=15
                        score=cost+penalty
                        if j not in new or score<new[j][0]:
                            new[j]=(score,lines+(' '.join(words[i:j]),))
                states=new
            if n in states:
                cost,lines=states[n]
                if any(fm.horizontalAdvance(line)>934 for line in lines): continue
                score=cost+2.4*(60-size)+4*count
                if best is None or score<best[0]: best=(score,size,lines,h)
        if best and size<=best[1]-5: break
    if best: return best[1:]
    return None

def draw_prompt(p,prompt,font):
    result=layout(prompt,font)
    if not result:
        p.setFont(font(18))
        p.drawText(QRectF(73,260,934,222),Qt.AlignCenter|Qt.TextWrapAnywhere,prompt)
        return
    size,lines,h=result
    p.setFont(font(size))
    y=371-h*len(lines)/2
    for line in lines:
        p.drawText(QRectF(73,y,934,h),Qt.AlignCenter|Qt.TextSingleLine,line)
        y+=h
