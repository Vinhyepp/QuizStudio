"""Original quiz instrumental, 32 bars at 96 bpm."""
import numpy as np,wave
from game import BASE
rate=48000
beat=30000
buf=np.zeros(128*beat)
rng=np.random.default_rng(112)
def add(start,a):
    i=round(start*beat)%len(buf)
    n=min(len(a),len(buf)-i)
    buf[i:i+n]+=a[:n]
    if n<len(a):buf[:len(a)-n]+=a[n:]
def note(start,midi,length,vol,kind):
    t=np.arange(round(length*beat))/rate
    phase=2*np.pi*t*440*2**((midi-69)/12)
    if kind=='pad':
        y=np.sin(phase)+.16*np.sin(phase*2)
        env=np.minimum(t*14,1)*np.exp(-1.4*t)
    elif kind=='bass':
        y=np.sin(phase)+.32*np.sin(phase*2)+.09*np.sin(phase*3)
        env=np.minimum(t*90,1)*np.exp(-2*t)
    else:
        y=np.sin(phase+.65*np.exp(-9*t)*np.sin(2*phase))+.14*np.sin(phase*3)
        env=np.minimum(t*130,1)*np.exp(-5*t)
    add(start,y*vol*env*np.minimum(1,(t[-1]-t)*18))
chords=[(41,57,60,64,67),(43,55,59,62,69),(40,55,59,62,64),(45,57,60,64,67),
        (38,53,57,60,64),(43,55,60,62,65),(36,55,59,62,64),(36,52,55,57,62)]
for bar in range(32):
    at=4*bar
    root,*ch=chords[bar%8]
    for j,k in enumerate(ch):
        note(at+j*.026,k,2.9,.19,'pad')
        if bar//8!=2: note(at+2.5+j*.014,k,.85,.11,'pad')
    for offset,k in [(0,root),(1.5,root+7),(2.5,root+12)]:
        note(at+offset,k,1.1,.4 if not offset else .23,'bass')
    if bar%4!=3:
        for j,off in enumerate(([.5,1,2.5,3.25],[0,1.5,2.5],[.5,1.75,2,3])[bar%4]):
            pitch=ch[(j+(bar//8)+bar)%4]+12
            note(at+off,pitch,1.15,.21,'bell')
            note(at+off+.75,pitch,.9,.045,'bell')
    t=np.arange(10000)/rate
    for off in ([0,2] if bar//8!=2 else [0]):
        add(at+off,.5*np.sin(2*np.pi*(53*t+1.7*(1-np.exp(-40*t))))*np.exp(-22*t))
    for off in (1,3):
        add(at+off,.085*rng.normal(size=t.size)*np.exp(-31*t)*np.minimum(1,t*400))
    for off in (.5,1.5,2.5,3.5):
        add(at+off,.037*np.diff(rng.normal(size=t.size+1))*np.exp(-60*t))
with wave.open(str(BASE/'nhac-nen.wav'),'wb') as f:
    f.setparams((1,2,rate,0,'NONE','NONE'))
    f.writeframes(np.clip(buf*1050/np.std(buf),-8000,8000).astype('<i2').tobytes())
