from pathlib import Path
import random,unicodedata
r=random.Random(20261216)
p=Path(__file__).with_name('cauhoi.txt')
lines=p.read_text('utf-8-sig').splitlines()[:30]
def add(cat,q,a,*other):
    lines.append('|'.join(map(str,[cat,q,a,*other])))
def group(cat,raw):
    for pair in raw.split(';'):
        q,*ans=pair.strip().split('=')
        add(cat,q,*ans)
group('Tục ngữ','''Một cây làm chẳng nên non, ba cây chụm lại nên …=hòn núi cao;
Đi một ngày đàng, học một …=sàng khôn;
Có chí thì …=nên;
Tốt gỗ hơn …=tốt nước sơn;
Đói cho sạch, rách cho …=thơm;
Một con ngựa đau, cả tàu …=bỏ cỏ;
Thương người như thể …=thương thân;
Chớ thấy sóng cả mà ngã …=tay chèo;
Cái khó ló …=cái khôn;
Có làm thì mới …=có ăn;
Một miếng khi đói bằng một gói khi …=no;
Lời nói chẳng mất tiền mua, lựa lời mà nói cho …=vừa lòng nhau;
Một điều nhịn, chín điều …=lành;
Mưa dầm thấm …=lâu;
Tấc đất tấc …=vàng;
Không thầy đố mày …=làm nên;
Học ăn, học nói, học gói, học …=mở;
Một mặt người bằng mười mặt …=của;
Kiến tha lâu cũng đầy …=tổ;
Bầu ơi thương lấy bí cùng, tuy rằng khác giống nhưng chung một …=giàn;
Anh em như thể tay …=chân;
Có mới nới …=cũ;
Tre già măng …=mọc;
Lửa thử vàng, gian nan thử …=sức;
Đất lành chim …=đậu;
Thuốc đắng dã …=tật;
Một nụ cười bằng mười thang thuốc …=bổ;
Ăn trông nồi, ngồi trông …=hướng;
Ở hiền gặp …=lành;
Người đẹp vì lụa, lúa tốt vì …=phân;
Chân cứng đá …=mềm;
Góp gió thành …=bão;
Đoàn kết thì sống, chia rẽ thì …=chết;
Nước chảy đá …=mòn;
Cây ngay không sợ chết …=đứng;
Đánh kẻ chạy đi, không ai đánh kẻ chạy …=lại;
Thất bại là mẹ …=thành công=của thành công;
Có bột mới gột nên …=hồ;
Gieo gió gặt …=bão;
Trăm nghe không bằng một …=thấy''')
group('Đố vui','''Thứ gì có răng mà không nhai, thường dùng để chải tóc?=Lược=Cái lược;
Đồ gì có mặt, có kim, chỉ giờ nhưng chẳng biết khâu?=Đồng hồ=Cái đồng hồ;
Cây gì có kim, có chỉ, thợ may dùng để vá áo bằng tay?=Kim khâu=Cây kim=Kim=Kim may;
Vật gì đi khắp thế giới mà vẫn nằm ở góc phong bì?=Tem=Con tem=Tem thư;
Cái gì càng lau người khác thì bản thân càng ướt?=Khăn=Khăn tắm=Cái khăn;
Cái gì có cổ và hai tay nhưng không có đầu, mặc được?=Áo=Cái áo=Áo sơ mi;
Cái gì có nhiều phím trắng đen, dùng để chơi nhạc?=Đàn piano=Piano=Dương cầm=Đàn dương cầm;
Con gì mang nhà xoắn trên lưng, bò chậm sau mưa?=Ốc sên=Con ốc sên;
Con gì tám chân, giăng tơ bắt mồi?=Nhện=Con nhện;
Đồ gì xòe ra che mưa, gấp lại khi vào nhà?=Ô=Dù=Cái ô=Cái dù;
Quả gì vỏ xanh, ruột đỏ, thường có hạt đen?=Dưa hấu=Quả dưa hấu;
Vật gì cháy càng lâu càng ngắn, thường cắm lên bánh sinh nhật?=Nến=Cây nến=Đèn cầy;
Cái gì luôn ở phía trước mà ta chưa từng sống qua?=Tương lai=Ngày mai;
Cái gì đập thì sống, ngừng đập lâu thì nguy hiểm?=Tim=Trái tim=Quả tim;
Con gì có cánh, gáy ò ó o báo sáng?=Gà trống=Con gà trống;
Bánh gì hình vuông, gói lá dong, thường ăn ngày Tết?=Bánh chưng;
Bánh gì tròn, tượng trưng cho trời trong truyện Lang Liêu?=Bánh giầy=Bánh dày=Bánh giày;
Loại đèn nào có năm cánh, thường rước trong đêm Trung thu?=Đèn ông sao=Đèn sao;
Loại quả nào có nước ngọt bên trong, cơm trắng, vỏ xơ?=Dừa=Quả dừa=Trái dừa;
Vật nào có hai lưỡi, hai vòng để xỏ ngón tay, dùng cắt giấy?=Kéo=Cái kéo;
Con gì không chân, bò bằng bụng, có lưỡi chẻ đôi?=Rắn=Con rắn;
Con gì mắt đỏ, tai dài, thích ăn cà rốt trong truyện tranh?=Thỏ=Con thỏ;
Vật gì có ruột chì, viết xong có thể tẩy?=Bút chì=Cây bút chì;
Vật gì giữ giấy bằng hai quai kim loại và thân thép đen?=Kẹp bướm=Kẹp giấy=Kẹp càng cua;
Cái gì có lưỡi kim loại gắn vào cán để bổ củi?=Rìu=Cái rìu=Búa bổ củi''')
group('Khoa học','''Hành tinh nào thường được gọi là hành tinh đỏ?=Sao Hỏa;
Vệ tinh tự nhiên duy nhất của Trái Đất là gì?=Mặt Trăng=Trăng;
Ngôi sao ở trung tâm hệ Mặt Trời tên là gì?=Mặt Trời;
Hành tinh lớn nhất hệ Mặt Trời là gì?=Sao Mộc;
Hành tinh nào có hệ vành đai nổi bật nhất hệ Mặt Trời?=Sao Thổ;
Khí nào chiếm nhiều nhất trong khí quyển Trái Đất?=Nitơ=Nitrogen=N2;
Công thức hóa học của nước là gì?=H2O;
Khí nào cây hấp thụ để quang hợp?=CO2=Cacbon đioxit=Khí cacbonic=Carbon dioxide;
Chất sắc tố nào giúp lá cây có màu xanh?=Diệp lục=Chất diệp lục=Chlorophyll;
Nước chuyển từ thể lỏng sang thể rắn gọi là gì?=Đông đặc=Đông đá=Đóng băng=Sự đông đặc;
Hơi nước biến thành giọt nước gọi là hiện tượng gì?=Ngưng tụ=Sự ngưng tụ;
Cơ quan nào giúp người trao đổi khí khi hô hấp?=Phổi=Lá phổi;
Bộ phận nào của mắt quyết định màu mắt?=Mống mắt=Tròng đen;
Đơn vị đo cường độ dòng điện trong hệ SI là gì?=Ampe=A=Ampere;
Đơn vị đo lực trong hệ SI là gì?=Newton=N=Niutơn;
Nhiệt kế dùng để đo đại lượng nào?=Nhiệt độ;
Dụng cụ nào dùng kim nam châm để xác định hướng?=La bàn;
Hình tam giác có ba cạnh bằng nhau gọi là gì?=Tam giác đều=Hình tam giác đều;
Góc vuông bằng bao nhiêu độ?=90=90 độ;
Một vòng tròn đầy đủ có bao nhiêu độ?=360=360 độ;
Trong hệ thập phân, số nguyên tố nhỏ nhất là số nào?=2=Hai;
Số chẵn duy nhất là số nguyên tố là số nào?=2=Hai;
Màu nào có bước sóng dài nhất trong quang phổ nhìn thấy?=Đỏ=Màu đỏ;
Kim loại nào ở thể lỏng ở 25 độ C, thường có trong nhiệt kế cổ?=Thủy ngân=Hg;
Lực nào kéo vật rơi về phía Trái Đất?=Trọng lực=Lực hấp dẫn=Lực hút Trái Đất''')
group('Văn hóa','''Ai là tác giả của bài thơ Lượm?=Tố Hữu;
Ai là tác giả truyện ngắn Lão Hạc?=Nam Cao;
Nhà văn nào viết Tắt đèn?=Ngô Tất Tố;
Nhà văn nào viết Vợ nhặt?=Kim Lân;
Nhà thơ nào viết bài Sóng?=Xuân Quỳnh;
Ai sáng tác bài thơ Đồng chí?=Chính Hữu;
Nhà văn nào viết Đất rừng phương Nam?=Đoàn Giỏi;
Ai là tác giả của Bình Ngô đại cáo?=Nguyễn Trãi;
Ai là tác giả của Truyện Lục Vân Tiên?=Nguyễn Đình Chiểu;
Nhân vật nào trong truyện cổ tích có cây đàn thần và niêu cơm thần?=Thạch Sanh;
Trong truyện Tấm Cám, Tấm nuôi con cá gì?=Cá bống=Bống;
Ai cưỡi ngựa sắt đánh giặc Ân trong truyền thuyết Việt Nam?=Thánh Gióng=Gióng=Phù Đổng Thiên Vương;
Ai là thần núi trong truyền thuyết Sơn Tinh, Thủy Tinh?=Sơn Tinh;
Tên người con gái vua Hùng trong truyện Sơn Tinh, Thủy Tinh là gì?=Mị Nương;
Trong truyền thuyết, ai trả gươm báu cho Rùa Vàng?=Lê Lợi=Lê Thái Tổ;
Nhân vật nào làm bánh chưng và bánh giầy dâng vua Hùng?=Lang Liêu;
Nhạc sĩ nào sáng tác Tiến quân ca?=Văn Cao;
Đàn dân tộc Việt Nam nào chỉ có một dây, còn gọi là độc huyền cầm?=Đàn bầu;
Ngày Tết Trung thu rơi vào rằm tháng mấy âm lịch?=8=Tháng 8=Tám=Tháng tám;
Tết Đoan Ngọ rơi vào ngày mùng mấy tháng 5 âm lịch?=5=Năm=Mùng 5;
Trong 12 con giáp Việt Nam, con nào đứng đầu?=Chuột=Tý=Con chuột;
Con giáp đứng ngay sau Tý là gì?=Sửu=Trâu=Con trâu;
Con giáp đứng ngay trước Hợi là gì?=Tuất=Chó=Con chó;
Môn thể thao nào dùng vợt và quả cầu có lông vũ?=Cầu lông;
Môn cờ nào có quân tướng, sĩ, tượng, xe, pháo, mã, tốt?=Cờ tướng''')
def lists(raw):
    return [pair.split(':') for pair in raw.split(';')]
for country,city in lists('Việt Nam:Hà Nội;Pháp:Paris;Đức:Berlin;Ý:Roma|Rome;Bồ Đào Nha:Lisbon|Lisboa;Tây Ban Nha:Madrid;Canada:Ottawa;Úc:Canberra;Hàn Quốc:Seoul;Trung Quốc:Bắc Kinh|Beijing;Ấn Độ:New Delhi;Lào:Viêng Chăn|Vientiane;Campuchia:Phnom Penh|Phnôm Pênh;Philippines:Manila;Malaysia:Kuala Lumpur;Hy Lạp:Athens|Athena;Ai Cập:Cairo;Nga:Moskva|Moscow|Matxcova;Na Uy:Oslo;Thụy Điển:Stockholm;Phần Lan:Helsinki;Đan Mạch:Copenhagen;Áo:Vienna|Wien|Viên;Ba Lan:Warsaw|Warszawa;Hungary:Budapest;Ireland:Dublin;Argentina:Buenos Aires;Brazil:Brasilia;Peru:Lima;Chile:Santiago;Cuba:Havana|La Habana;New Zealand:Wellington;Thổ Nhĩ Kỳ:Ankara;Bỉ:Brussels|Bruxelles;Iceland:Reykjavik;Nepal:Kathmandu;Mông Cổ:Ulaanbaatar|Ulan Bator;Bồ Đào Nha:Lisbon;Pakistan:Islamabad;Bangladesh:Dhaka;Kenya:Nairobi;Maroc:Rabat;Mexico:Mexico City|Thành phố Mexico;Colombia:Bogota;Uruguay:Montevideo;Croatia:Zagreb;Bulgaria:Sofia;Romania:Bucharest;Serbia:Belgrade;Séc:Prague|Praha'):
    if city=='Lisbon': continue
    add('Địa lý',f'Thủ đô của {country} là gì?',city)
for symbol,element in lists('H:Hiđro|Hydrogen;C:Cacbon|Carbon;O:Oxi|Oxygen;N:Nitơ|Nitrogen;S:Lưu huỳnh|Sulfur;P:Photpho|Phosphorus;Fe:Sắt;Cu:Đồng;Ag:Bạc;Au:Vàng;K:Kali;Na:Natri;Ca:Canxi;Hg:Thủy ngân;Al:Nhôm;Zn:Kẽm;Pb:Chì;Sn:Thiếc;Si:Silic;Mg:Magie|Magnesium;Cl:Clo|Chlorine;He:Heli|Helium;Li:Liti|Lithium;Pt:Bạch kim|Platin;Ba:Bari;Ni:Niken;Br:Brom;I:Iốt;Ne:Neon;Ar:Argon'):
    add('Hóa học',f'Nguyên tố nào có ký hiệu hóa học là {symbol}?',element)
for category,words in {
'con vật':'chim sẻ,cá heo,cá voi,cá sấu,chim cánh cụt,sư tử,báo đốm,hà mã,tê giác,gấu trúc,chim công,đại bàng,bạch tuộc,chuồn chuồn,bọ rùa,ong mật,hải cẩu,cá mập,ngựa vằn,chim én,chim cú,đom đóm,cào cào,ốc sên,kỳ nhông,cá chép,bồ câu,cá rô,chim sâu,chim gõ kiến',
'đồ vật':'bàn chải,bút mực,thước kẻ,bảng đen,cặp sách,đèn pin,máy bay,điện thoại,máy tính,bàn phím,xe đạp,xe máy,xe buýt,tàu hỏa,thuyền buồm,máy ảnh,khăn quàng,kính mắt,đôi dép,mũ bảo hiểm,áo dài,áo mưa,bình nước,quạt điện,tủ lạnh,máy giặt,nồi cơm,chảo rán,cái kéo,cái búa',
'món ăn':'bánh mì,phở bò,bún chả,bún bò,cơm tấm,bánh cuốn,bánh xèo,bánh bèo,bánh trôi,bánh chưng,chả giò,nem rán,gỏi cuốn,xôi gấc,chè sen,bánh trung thu,bánh bao,bánh flan,mì quảng,cao lầu',
'trái cây':'thanh long,chôm chôm,măng cụt,sầu riêng,mãng cầu,dưa lưới,dưa hấu,đu đủ,vú sữa,chanh dây,hồng xiêm,việt quất,dâu tây,bưởi da xanh,cam sành,chuối tiêu,nhãn lồng,quả đào,quả ổi,quả lê',
'môn thể thao':'bóng đá,bóng bàn,bóng rổ,bóng chuyền,cầu lông,quần vợt,bơi lội,đấu kiếm,nhảy cao,nhảy xa,cử tạ,đua xe đạp,đua thuyền,bắn cung,cờ vua,cờ tướng,leo núi,trượt băng,chạy tiếp sức,thể dục dụng cụ',
'thiên nhiên':'cầu vồng,mặt trời,mặt trăng,ngôi sao,thiên hà,sao băng,núi lửa,đại dương,thác nước,dòng sông,băng tuyết,sấm sét,mưa rào,bầu trời,rừng cây,sa mạc,đồi núi,bãi biển,hoàng hôn,bình minh'}.items():
    for i,word in enumerate(words.split(',')):
        letters=list(word.upper().replace(' ',''))
        if i%2==0:
            r.shuffle(letters)
            add('Ô chữ',f'Xếp chữ thành tên {category}: '+ ' • '.join(letters),word.capitalize())
        else:
            mask=' '.join(' '.join(c if j%2==0 else '_' for j,c in enumerate(part)) for part in word.upper().split())
            add('Điền chữ',f'Tìm từ về {category}: '+mask,word.capitalize())
for a,b in lists('Monday:Thứ hai|Thứ 2;Tuesday:Thứ ba|Thứ 3;Wednesday:Thứ tư|Thứ 4;Thursday:Thứ năm|Thứ 5;Friday:Thứ sáu|Thứ 6;Saturday:Thứ bảy|Thứ 7;Sunday:Chủ nhật;January:Tháng một|Tháng 1;February:Tháng hai|Tháng 2;March:Tháng ba|Tháng 3;April:Tháng tư|Tháng 4;May:Tháng năm|Tháng 5;June:Tháng sáu|Tháng 6;July:Tháng bảy|Tháng 7;August:Tháng tám|Tháng 8;September:Tháng chín|Tháng 9;October:Tháng mười|Tháng 10;November:Tháng mười một|Tháng 11;December:Tháng mười hai|Tháng 12;rainbow:cầu vồng;sunflower:hoa hướng dương;butterfly:bướm|con bướm;elephant:voi|con voi;penguin:chim cánh cụt;dolphin:cá heo;watermelon:dưa hấu;pineapple:dứa|thơm|khóm;strawberry:dâu tây;dragon fruit:thanh long;library:thư viện;hospital:bệnh viện;airport:sân bay;school:trường học|trường;teacher:giáo viên|thầy giáo|cô giáo;doctor:bác sĩ;farmer:nông dân;firefighter:lính cứu hỏa|lính chữa cháy;singer:ca sĩ;engineer:kỹ sư;dentist:nha sĩ;umbrella:ô|dù|cái ô|cái dù;breakfast:bữa sáng|bữa ăn sáng;midnight:nửa đêm|0 giờ;sunrise:bình minh|mặt trời mọc;sunset:hoàng hôn|mặt trời lặn;mountain:núi|ngọn núi;island:đảo|hòn đảo;river:sông|dòng sông;ocean:đại dương;forest:rừng|khu rừng'):
    add('Tiếng Anh',f'Từ “{a}” trong tiếng Anh có nghĩa gì trong tiếng Việt?',b)
for i in range(12):
    a,b=r.randint(3,12),r.randint(2,9)
    add('Tính nhanh',f'{a+i} × {b} + {i+5} = ?', (a+i)*b+i+5)
    add('Suy luận',f'Tìm số tiếp theo nếu mỗi bước cộng cùng một số: {i+2}, {i+2+b}, {i+2+2*b}, {i+2+3*b}, …',i+2+4*b)
    add('Hình học',f'Hình chữ nhật dài {i+15} cm, rộng {b} cm. Diện tích là bao nhiêu cm²?',(i+15)*b,f'{(i+15)*b} cm²',f'{(i+15)*b} cm2')
    add('Tính nhẩm',f'Mua {i+3} quyển vở, mỗi quyển {a} nghìn đồng. Hết bao nhiêu nghìn đồng?',(i+3)*a,f'{(i+3)*a} nghìn',f'{(i+3)*a}000')
    add('Đổi đơn vị',f'{i+1} giờ {a+13} phút bằng bao nhiêu phút?',(i+1)*60+a+13,f'{(i+1)*60+a+13} phút')
    add('Tính nhanh',f'{(i+1)*5}% của {20*b} bằng bao nhiêu?',(i+1)*b)
    add('Hình học',f'Chu vi hình vuông có cạnh {i+6} cm là bao nhiêu cm?',4*(i+6),f'{4*(i+6)} cm')
    add('Suy luận',f'Có {i+3} con gà và {b} con bò. Cả đàn có bao nhiêu chân?',2*(i+3)+4*b,f'{2*(i+3)+4*b} chân')
    add('Đổi đơn vị',f'{i+1} km và {a*15} m bằng bao nhiêu mét?',1000*(i+1)+a*15,f'{1000*(i+1)+a*15} m')
    add('Tính nhẩm',f'Chia đều {b*(i+4)} viên kẹo cho {i+4} bạn. Mỗi bạn nhận mấy viên?',b,f'{b} viên')
seen={}
for line in lines:
    cat,prompt,*answers=line.split('|')
    assert answers and all(answers) and len(prompt)<=120,line
    if prompt in seen: assert seen[prompt]==line,(seen[prompt],line)
    seen[prompt]=line
p.with_name('cauhoi.generated.txt').write_text('\n'.join(seen.values())+'\n',encoding='utf8')
print(len(seen))
