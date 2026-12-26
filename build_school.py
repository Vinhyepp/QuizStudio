from game import BASE,norm,questions
from collections import defaultdict,Counter
import sqlite3
old=defaultdict(list)
for c,q,a in questions('quiz-1000.txt'):old[c].append((q,a))
groups={}
for line in (BASE/'school.txt').read_text('utf-8-sig').splitlines():
    if not line:continue
    if line.startswith('#'):
        cat=line[1:]
        rows=groups[cat]=[]
    elif line.startswith('@'):
        name,ids=line[1:].split(':')
        rows.extend(old[name][int(i)-1] for i in ids.split())
    else:
        for item in line.split(';'):
            q,a=item.split('=')
            if cat=='Tục ngữ':q='Điền từ còn thiếu. “'+q+'”'
            elif not q.endswith(('?','.')):q+='?'
            rows.append((q,a.split('/')))
import random
rng=random.Random(2526)
seen=set()
out=[]
for c,rows in groups.items():
    assert len(rows)==50,c
    if c!='Toán tư duy':
        rest=rows[1:]
        rng.shuffle(rest)
        rows[1:]=rest
assert len(groups)==20
numbers="không một hai ba bốn năm sáu bảy tám chín mười".split()
for season in range(50):
    for c,rows in groups.items():
        q,keys=rows[season]
        keys=list(keys)

        if c=='Văn hóa' and 'tháng' in keys[0]:
            digits=next((x for x in keys if x.replace(' ','').isdigit()),None)
            if digits:keys.insert(0,digits.replace(' ','-'))
        if keys[0]=='Tết ông Công ông Táo':keys=['Ông Táo','Tết ông Công ông Táo','Ông Công ông Táo']
        if keys[0]=='Gấu trúc lớn':keys=['Gấu trúc','Gấu trúc lớn']
        if keys[0]=='trực thăng':keys.append('máy bay trực thăng')
        if keys[0]=='xích':keys.extend(['dây xích','sên'])
        if c=='Động vật' and q.startswith(('Con gì','Loài','Chim nào','Loại côn','Thú','Cá nào')):keys+=['con '+keys[0]]
        if c=='Địa lý':q=q.replace('tỉnh hoặc thành phố trực thuộc trung ương nào theo địa giới năm 2026','tỉnh hoặc thành phố nào')
        if keys[0]=='Gỏi cuốn tôm thịt':keys.insert(0,'gỏi cuốn')
        if c=='Thực vật' and keys[0] in ('chuối','dứa','thanh long','dưa hấu','sầu riêng','măng cụt','chôm chôm','gấc','dừa','chanh','đu đủ'):
            keys.extend(['quả '+keys[0],'trái '+keys[0]])
        if c=='Tục ngữ' and q.startswith('Điền phần'):q=q.replace('Điền phần còn thiếu.', 'Điền từ còn thiếu.')
        if keys[0].isdigit():
            n=int(keys[0])
            if n<=10:keys.append(numbers[n])
            if n==4:keys.append('tư')
            if 10<n<20:keys.append('mười '+('lăm' if n==15 else numbers[n%10]))
            if 20<=n<100:keys.append((numbers[n//10]+' mươi '+({1:'mốt',5:'lăm',0:''}.get(n%10,numbers[n%10]))).strip())
            if n==100:keys.extend(['một trăm','một trăm độ'])
            if 'năm nào' in q:keys.append('năm '+str(n))
            for unit in ['phút','giây','mét','độ','tuổi','giờ','ngày','cm']:
                if q.rstrip('?').endswith(' '+unit):keys.append(str(n)+' '+unit)
        if c=='Lịch sử' and keys[0]=='Hồ Chí Minh':keys.extend(['Chủ tịch Hồ Chí Minh','HCM','Bác','Chủ tịch HCM'])

        if c=='Toán dễ' and q[0].isdigit() and '×' in q and q[-2].isdigit():q=q[:-1]+' bằng bao nhiêu?'
        assert norm(q) not in seen,q
        seen.add(norm(q))
        out.append('|'.join([c,q,*dict.fromkeys(keys)]))
tmp=BASE/'school.tmp'
tmp.write_text('\n'.join(out)+'\n','utf8')
assert len(questions(tmp))==1000
tmp.replace(BASE/'quiz-school.txt')
print('50 x 20 OK')
