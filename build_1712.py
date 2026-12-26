from game import BASE,questions,norm
import random
r=random.Random(171226)
rows=[]
def add(cat,q,a):
    rows.append('|'.join([cat,q,str(a)]))
for line in """Đố vui|Cái gì có hai chân nhưng chỉ đứng yên để bạn đeo lên mắt?|Kính|Kính mắt|Mắt kính|Cặp kính|Kính đeo mắt
Âm nhạc|Nhạc cụ gì có phím đen trắng và thường được gọi là dương cầm?|Piano|Đàn piano|Đàn dương cầm
Đời sống|Khi mất điện, ta thường dùng vật gì có pin và chùm sáng để soi đường?|Đèn pin|Đèn
Đố mẹo|Trong cuộc đua, bạn vượt qua người đứng thứ nhì. Bạn lên hạng mấy?|2|Nhì|Thứ nhì|Thứ hai|Hai|Hạng 2
Tiếng Việt|Ghép tiếng gì sau cả “hoa” và “đồng” để được tên một loài hoa và một loại tiền kim loại?|Xu|Xu
Ẩm thực|Món bánh nào ở Huế được gói trong lá dong, làm bằng bột gạo, có nhân tôm thịt và tên bắt đầu bằng N?|Nậm|Bánh nậm
Thể thao|Trong bóng đá, cầu thủ nào được dùng tay bắt bóng trong vòng cấm đội mình khi bóng đang trong cuộc?|Thủ môn|Thủ thành
Đố vui|Vật gì có hai bàn đạp, hai bánh xe và chạy bằng sức chân người?|Xe đạp|Chiếc xe đạp
Tính nhanh|Hai chục cộng với nửa tá bằng bao nhiêu?|26|Hai mươi sáu
Cổ tích|Trong truyện Cây khế, chim hẹn trả một cục gì cho mỗi quả khế?|Vàng|Cục vàng
Đời sống|Tờ giấy nhỏ có răng cưa, dán lên bì thư để trả cước bưu điện gọi là gì?|Tem|Tem thư|Con tem
Thiên nhiên|Loài cây nào thường có gai thay lá, mọc nhiều ở sa mạc?|Xương rồng|Cây xương rồng
Lễ hội|Vào dịp Tết, người đầu tiên đến nhà chúc năm mới được gọi là người xông gì?|Đất|Nhà|Xông đất|Xông nhà
Tiếng Việt|Điền tiếng thiếu trong cụm “long lanh như hạt … mai”.|Sương|Sương mai
Đố mẹo|Một người có 5 chị em gái cùng cha mẹ. Mỗi cô đều có đúng một anh trai chung. Gia đình có mấy người con?|6|Sáu
Đồ vật|Vật gì có nhiều bậc, dựng lên để trèo cao rồi có thể cất đi?|Thang|Cái thang|Thang tre|Thang nhôm
Ẩm thực|Loại bánh giòn rỗng ruột nào thường được kẹp thịt, rau và đồ chua ở Việt Nam?|Bánh mì|Bánh mì thịt
Thiên nhiên|Loài cây nào có thân chia thành nhiều đốt, ruột thường rỗng, hay mọc thành bụi ở làng quê Việt Nam?|Tre|Cây tre|Trúc|Cây trúc
Cổ tích|Ai là người luôn tìm cách hãm hại Thạch Sanh để cướp công?|Lý Thông|Lí Thông
Đố vui|Vật gì được ném xuống nước để giữ cho tàu thuyền không trôi?|Mỏ neo|Neo|Cái neo""".splitlines():rows.append(line)
rows[1]='Âm nhạc|Nhạc cụ sáu dây thường được ôm trước ngực để đệm hát là đàn gì?|Ghi ta|Guitar|Đàn guitar|Đàn ghi ta|Tây ban cầm'
rows[4]='Tiếng Việt|Tiếng gì ghép sau “hải” thành đèn chỉ đường cho tàu, ghép sau “đăng” thành lên ngôi vua?|Đăng|Đăng quang'
rows[4]='Tiếng Việt|Điền tiếng còn thiếu trong câu “Lời chào cao hơn mâm …”.|Cỗ|Mâm cỗ'
rows[10]='Đời sống|Vật nhỏ hình chữ U dùng để ghim nhiều tờ giấy lại bằng dập ghim là gì?|Ghim|Kim bấm|Ghim bấm|Kim ghim|Đinh ghim'
rows[14]='Đố mẹo|Năm chị em gái có chung đúng một anh trai, ngoài ra không có anh chị em nào khác. Nhà có mấy người con?|6|Sáu'
rows[2]='Đố vui|Thứ gì mở ra thì có nhiều trang, khép lại nằm gọn trên giá, chứa cả một câu chuyện?|Sách|Quyển sách|Cuốn sách|Truyện|Quyển truyện|Cuốn truyện'
rows[4]='Tiếng Việt|Điền tiếng còn thiếu trong câu “Chim có tổ, người có …”.|Tông'
rows[7]='Đời sống|Loại xe nào có thùng chứa nước, vòi phun lớn và thường sơn đỏ để đi dập lửa?|Xe cứu hỏa|Xe chữa cháy|Cứu hỏa'
rows[16]='Ẩm thực|Bánh tròn có lỗ ở giữa, thường phủ đường hoặc sô cô la, tên tiếng Anh là gì?|Donut|Doughnut|Bánh donut|Bánh doughnut'
for i in range(20):
 def item(s):return s.split(';')[i]
 fruit=item('bánh rán;kem dừa;bắp rang;chè bưởi;thịt kho;cá kho;trứng rán;gà luộc;rau muống;cải thìa;đuôi bò;canh chua;bánh đúc;hủ tiếu;bánh giò;đậu xanh;khoai lang;hạt sen;dưa cải;mứt gừng')
 a=list(fruit.replace(' ','').upper())
 r.shuffle(a)
 add('Ô chữ','Xếp các chữ thành tên món ăn hoặc thực phẩm: '+' · '.join(a),fruit)
 obj=item('bàn ủi;đồng xu;túi xách;hộp bút;tấm rèm;ghế đá;chậu hoa;bật lửa;cần câu;tủ áo;đệm mút;tủ sách;đèn ngủ;khăn giấy;lọ mực;váy dài;giày da;xe kéo;dao cạo;ống hút')
 add('Điền chữ','Tìm tên vật dụng: '+' '.join('_' if j in (1,len(obj)-2) else c.upper() for j,c in enumerate(obj)),obj)
 en,vn=item('window,cửa sổ;door,cửa ra vào|cửa;horse,ngựa|con ngựa;apple,táo|quả táo|trái táo;purple,tím|màu tím;chair,ghế|cái ghế;snow,tuyết;mirror,gương|cái gương;rice,gạo|cơm|lúa;cloud,mây|đám mây;bridge,cầu|cây cầu;bread,bánh mì;garden,vườn|khu vườn;key,chìa khóa|chìa;boat,thuyền|tàu|con thuyền;carrot,cà rốt|củ cà rốt;duck,vịt|con vịt;hat,mũ|nón|cái mũ;clock,đồng hồ;rain,mưa|cơn mưa').split(',')
 add('Tiếng Anh',f'“{en}” dịch sang tiếng Việt là gì?',vn)
 a,b=item('đen,trắng;gần,xa;đúng,sai;đầy,vơi;trước,sau;nhớ,quên;trong,ngoài;trên,dưới;ít,nhiều;tối,sáng;vui,buồn;chìm,nổi;lên,xuống;dày,mỏng;rộng,hẹp;cũ,mới;tròn,méo;giàu,nghèo;nhận,cho;đến,đi').split(',')
 add('Trái nghĩa',f'Tìm từ trái nghĩa với “{a}”, bắt đầu bằng chữ {b[0].upper()}.',b)
 a,b=item('Nói có sách, mách có|chứng;Chậm mà|chắc;Biết người biết ta, trăm trận trăm|thắng;Mèo mù vớ cá|rán;Có tật giật|mình;Khéo ăn thì no, khéo co thì|ấm;Lá rụng về|cội;Cháy nhà ra mặt|chuột;Bút sa gà|chết;Đứng núi này trông núi|nọ;Học đi đôi với|hành;Ba chìm bảy|nổi;Thẳng như ruột|ngựa;Đầu xuôi đuôi|lọt;Ăn cháo đá|bát;Đàn gảy tai|trâu;Được voi đòi|tiên;Giấu đầu hở|đuôi;Bắt cá hai|tay;Nước đổ đầu|vịt').split('|')
 add('Tục ngữ',a+' …',b)
 v=item('xe cứu thương;tàu ngầm;máy kéo;xe tải;tàu điện;xe ba gác;ca nô;xe lu;xe đua;xe khách;xe cứu hỏa;trực thăng;xe tăng;thuyền nan;xe ngựa;xe lửa;xe ben;xe trượt;khinh khí cầu;xe tay ga')
 add('Điền chữ','Tìm phương tiện giao thông: '+' '.join('_' if j%3==1 and c!=' ' else c.upper() for j,c in enumerate(v)),v)
 a,b=item('Nhật Bản,yên|yen;Mỹ,đô la|đô la Mỹ|USD;Trung Quốc,nhân dân tệ|tệ|CNY;Thái Lan,baht|bạt;Anh,bảng Anh|bảng|GBP;Hàn Quốc,won;Việt Nam,đồng|VND|Việt Nam đồng;Đức,euro|EUR;Pháp,euro|EUR;Ý,euro|EUR;Tây Ban Nha,euro|EUR;Bồ Đào Nha,euro|EUR;Hà Lan,euro|EUR;Áo,euro|EUR;Bỉ,euro|EUR;Hy Lạp,euro|EUR;Phần Lan,euro|EUR;Ireland,euro|EUR;Croatia,euro|EUR;Slovakia,euro|EUR').split(',')
 if i<8:add('Tiền tệ',f'Đơn vị tiền tệ chính thức của {a} là gì?',b)
 else:
  a,b=item('0;0;0;0;0;0;0;0;Hà Nội,sông Hồng|Hồng;Đà Nẵng,sông Hàn|Hàn;Huế,sông Hương|Hương;London,sông Thames|Thames;Paris,sông Seine|Seine;Ai Cập,sông Nile|Nile|sông Nin|Nin;Trung Quốc,Trường Giang|sông Trường Giang|Dương Tử;Tây Nguyên,cà phê;Bến Tre,dừa;Bắc Ninh,quan họ;Hội An,đèn lồng;Phú Quốc,nước mắm').split(',')
  add('Địa danh',f'Điền tên gắn với {a}: {b[0].upper()}'+''.join(' _' if ch!=' ' else '  /  ' for ch in b.split('|')[0][1:]),b)
 word=item('hoa hồng;hoa sen;hoa cúc;hoa lan;hoa ly;hoa đào;hoa sữa;hoa súng;hoa giấy;hoa phượng;hoa ban;hoa nhài;hoa huệ;hoa gạo;hoa cau;hoa cải;hoa bưởi;hoa sim;hoa mận;hoa bí')
 letters=list(word.replace(' ','').upper());r.shuffle(letters)
 add('Ô chữ','Ghép chữ thành tên một loài hoa: '+' · '.join(letters),word+'|'+word[4:])
 add('Tính nhanh',f'Có {3+i} xe đạp và {2+i%4} xe ba bánh. Đếm được tất cả bao nhiêu bánh xe?',2*(3+i)+3*(2+i%4))
 add('Thời gian',f'Đồng hồ chỉ {6+i%6} giờ {10+i} phút. Còn mấy phút nữa đến {7+i%6} giờ đúng?',50-i)
 add('Mua sắm',f'Mua {2+i%5} cây bút, giá {4+i} nghìn một cây. Đưa 200 nghìn, được thối lại mấy nghìn?',200-(2+i%5)*(4+i))
 add('Suy luận',f'Bạn xếp thứ {3+i} từ đầu và thứ {4+i%7} từ cuối hàng. Hàng có mấy người?',6+i+i%7)
 add('Đố số',f'Số có hai chữ số, hàng chục là {2+i%7}, hàng đơn vị là {1+i%9}. Đảo hai chữ số được số nào?',10*(1+i%9)+2+i%7)
 block=rows[-13:]
 del rows[-13:]
 for _ in range(1000):
  r.shuffle(block)
  kinds=[x.split('|')[0] for x in rows[-2:]+block]
  if all(kinds[j] not in kinds[j-2:j] for j in range(2,len(kinds))):break
 rows.extend(block)
old={norm(q) for f in ['cauhoi.txt','cauhoi-coban.txt','cauhoi-de.txt','cauhoi-tiep.txt'] for k,q,b in questions(f)}
seen=set()
for row in rows:
 key=norm(row.split('|')[1])
 if key in old or key in seen:print(row)
 seen.add(key)
(BASE/'quiz-1712.txt').write_text('\n'.join(rows)+'\n','utf8')
print(len(questions('quiz-1712.txt')))
