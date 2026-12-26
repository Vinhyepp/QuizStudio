from game import questions,norm,BASE
from collections import defaultdict
import random
r=random.Random(1612)
intro=questions('cauhoi-de.txt')[:20]
pool=defaultdict(list)
for row in questions('easy-extra.txt'):pool[row[0]].append(row)
a=questions('cauhoi-coban.txt')
def add(k,ids,source=a):
 rows=[x for x in source if x[0]==k]
 pool[k].extend(rows[i] for i in ids)
for k in ('Ô chữ','Điền chữ'):
 rows=[x for x in a if x[0]==k and len(norm(x[2][0]))<=8 and x[2][0] not in ['Chim cánh cụt','Đồng hồ','Đũa','Chuối','Điện thoại','Bàn chải','Cặp sách','Bún chả','Bánh chưng','Ốc sên','Cờ tướng','Cầu lông','Cái kéo','Mặt trăng','Mặt trời','Dưa hấu']]
 pool[k]=r.sample(rows,38)
add('Tục ngữ',[i for i in range(45) if i not in (0,2,4,5,6,28,36)])
add('Tiếng Anh',[0,2,4,6,7,9,11,12,14,16,18]+[i for i in range(19,50) if i not in (22,23,26,40)])
add('Đố vui',[i for i in range(4,27) if i!=15])
add('Văn hóa',[i for i in range(25) if i not in (1,6,8)])
add('Khoa học',[i for i in range(28) if i not in (15,16,17,24,25)])
add('Địa lý',[1,2,4,5,6,7,8,10,13,14,16,18])
add('Tính nhanh',[0,2,*range(4,14)])
for k in ['Suy luận','Hình học','Tính nhẩm','Đổi đơn vị']:add(k,range(12))
add('Hóa học',[0,1,2,6,7,8,9,12,14,15])
add('Ghép từ',[0,1,2,4,6,7,9,10,16,17],questions())
add('Từ hai nghĩa',range(1,10),questions())
add('Thiên nhiên',[0,1])
add('Văn học',[1,2])
add('Đố mẹo',[1])


for k in ['Đổi đơn vị','Hình học','Suy luận','Hóa học','Tính nhẩm']:pool[k].pop()
blocks=[[] for _ in range(19)]
cursor=0
for k,rows in pool.items():
 r.shuffle(rows)
 for row in rows:
  blocks[cursor%19].append(row)
  cursor+=1
assert cursor==380
out=intro[:]
for block in blocks:
 for _ in range(10000):
  r.shuffle(block)
  seq=out[-3:]+block
  if all(all(seq[i][0]!=q[0] and norm(seq[i][2][0])!=norm(q[2][0]) for q in seq[i-3:i]) for i in range(3,len(seq))):break
 else:raise ValueError('spacing')
 out.extend(block)
assert len({norm(q) for k,q,b in out})==400
path=BASE/'cauhoi-de.txt'
path.write_text(''.join('|'.join((k,q,*b))+'\n' for k,q,b in out),'utf8')
print(len(out),len(set(x[0] for x in out)),min(len(set(q[0] for q in out[i:i+20])) for i in range(20,400,20)))
