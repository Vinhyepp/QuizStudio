from game import BASE,questions,norm
from collections import defaultdict
import random
solo={'Ca khúc','Du lịch','Thể thao','Lịch sử','Nhạc cụ','Công nghệ','Khoa học'}
book='Dế|Lão|Tắt|Bỉ|Số|Hai|Chữ|Đất rừng|Cho tôi|Vợ|Chiếc|Lặng|Những|Mảnh|Búp|Đất nước|Tuổi|Sống|Gió|Vợ'.split('|')
groups=defaultdict(list)
for line in (BASE/'topics.txt').read_text('utf-8-sig').splitlines():
    if '|' in line:
        cat,*fmt=line.split('|')
        continue
    pair,*clues=line.split(';')
    left,right=[v.strip().split('/') for v in pair.split('=')]
    options=[]
    for j,f in enumerate(fmt):
        if cat in solo and j!=(cat=='Công nghệ'):continue
        subject,ans=(right,left) if j else (left,right)
        if "~" in fmt[0] and clues:subject,ans=ans,subject
        prompt=f.format(subject[0]).replace('~',clues[min(j,len(clues)-1)] if clues else subject[0])
        if cat=='Mười hai con giáp' and subject[0]=='Tỵ':prompt='Con vật nào đứng thứ sáu trong vòng mười hai con giáp?'
        if cat=='Văn học' and j:prompt=prompt.replace('#',book[len(groups[cat])])
        if cat=='Truyện dân gian' and j:prompt=prompt.replace('Trong truyện về','Trong chuyện về')
        if cat=='Ngày kỷ niệm':
            prompt=prompt.strip()
            ans=[ans[0].replace(' ',' tháng ')]+ans
        if cat=='Tết Việt' and not j:prompt=prompt.replace('Tết nào','Dịp lễ Tết nào')
        if cat=='Đặc sản' and j:
            ans=[ans[0].split(' xứ')[0].split(' đất')[0].split(' ở ')[0].split(' vùng')[0].split(' ăn cùng')[0].split(' Kiến')[0].split(' Vũng')[0].split(' Trảng')[0].split(' Thanh Trì')[0].split(' làng')[0].split(' cổ đô')[0].split(' cố đô')[0].split(' đỏ')[0]]
        if ans[0]=='nem chua hình trụ nhỏ':ans=['nem chua']
        if ans[0]=='chả mực giã tay':ans.append('chả mực')
        if ans[0]=='bánh ít lá gai':ans.append('bánh ít')
        if ans[0]=='bánh mì cay':ans.append('bánh mì que')
        if ans[0]=='đàn nhị':prompt=prompt.replace(', miền Nam gọi là đàn cò','')
        options.append('|'.join([cat,prompt,*ans]))
    groups[cat].append(options)
groups['Mười hai con giáp']+=groups.pop('Tết Việt')
rng=random.Random(2512)
seasons=[[] for _ in range(50)]
skip=0
for name,rows in sorted(groups.items(),key=lambda item:-len(item[1][0])):
    assert len(rows)==20,name
    rng.shuffle(rows)
    if len(rows[0])==2:
        for slot,row in zip([i for i in range(25) if i%5!=skip%5],rows):
            rng.shuffle(row)
            seasons[slot].append(row[0])
            seasons[slot+25].append(row[1])
        skip+=1
    else:
        slots=list(range(50))
        rng.shuffle(slots)
        for slot,row in zip(sorted(slots,key=lambda i:len(seasons[i])),rows):
            seasons[slot].append(row[0])
out=[]
for season in seasons:
    assert len(season)==20
    for _ in range(10000):
        rng.shuffle(season)
        trial=(out[-5:]+season)
        tags=[line.split('|')[0] for line in trial]
        if all(tag not in tags[max(0,i-5):i] for i,tag in enumerate(tags)):break
    else:raise ValueError('spacing')
    out.extend(season)
dest=BASE/'quiz-1000.txt'
tmp=dest.with_suffix('.tmp')
tmp.write_text('\n'.join(out)+'\n','utf8')
rows=questions(tmp)
old={norm(q) for path in [*BASE.glob('cauhoi*.txt'),BASE/'quiz-1712.txt'] for k,q,a in questions(path)}
print(len(rows),len({norm(q) for k,q,a in rows}),len({k for k,q,a in rows}))
for k,q,a in rows:
    if norm(q) in old:print('old',q)
assert len(rows)==len({norm(q) for k,q,a in rows})==1000
assert not old.intersection(norm(q) for k,q,a in rows)
assert all(len({x[0] for x in rows[i:i+20]})==20 for i in range(0,1000,20))
tmp.replace(dest)
