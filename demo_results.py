from studio import *
from media import speech
import av,numpy as np
from fractions import Fraction
app=QApplication([])
g=Game(':memory:',False)
s=Stage()
g.deck=[('Đuổi hình bắt chữ','Ghép hai hình',['Cá ngựa'])]
g.start(now=100)
names='@Vinh @Nam @Hải @Tiên @MèoMun @Hưng @Tùng @Minh @An @Bảo @Uyên @Lan @Sơn @Hà @Khoa @Vy @Thanh @Kiệt @Trâm @Phúc @My @Khôi @Châu @Trí @Cẩm'.split()
for i,name in enumerate(names[:21]): g.join(str(i),name)
sound=speech('Đáp án là cá ngựa. Xin chúc mừng những bạn đã trả lời đúng!')
schedule=[21,1,2,5,22,0,23,7,4,6,9,24,12,14,8,3]
g.demo=False
with av.open('QuizStudio-demo.mp4','w',options={'movflags':'+faststart'}) as out:
 v=out.add_stream('libx264',rate=30)
 v.width=1080;v.height=1920;v.pix_fmt='yuv420p'
 v.options={'preset':'veryfast','crf':'20'}
 a=out.add_stream('aac',rate=48000);a.layout='mono'
 for n in range(615):
    t=n/30
    if n%8==0 and n//8<len(schedule):
        k=schedule[n//8]
        g.submit(str(k),names[k],'ca ngua' if k not in (7,9,8) else 'cá',140+t)
    if n==150:
        g.reveal()
        g.revealed=145
    image=s.render(g,140+t)
    arr=np.frombuffer(image.constBits(),np.uint8).reshape(1920,1080,4)
    vf=av.VideoFrame.from_ndarray(arr,format='bgra')
    vf.pts=n;vf.time_base=Fraction(1,30)
    for pkt in v.encode(vf):out.mux(pkt)
    pcm=np.zeros((1,1600),dtype=np.int16)
    ix=(n-150)*1600
    if 0<=ix<len(sound):
        data=sound[ix:ix+1600];pcm[0,:len(data)]=data
    af=av.AudioFrame.from_ndarray(pcm,format='s16',layout='mono')
    af.sample_rate=48000;af.pts=n*1600;af.time_base=Fraction(1,48000)
    for pkt in a.encode(af):out.mux(pkt)
 for stream in (v,a):
    for pkt in stream.encode():out.mux(pkt)
print(g.finishers)
g.close()
