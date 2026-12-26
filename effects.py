"""Short original mono game sounds, generated once at 48 kHz."""
from functools import lru_cache
import numpy as np

RATE=48000

def tone(hz,seconds,decay,end=None):
    t=np.arange(round(seconds*RATE))/RATE
    phase=2*np.pi*(hz*t+((end or hz)-hz)*t*t/(2*seconds))
    env=np.minimum(t*500,1)*np.exp(-decay*t)*np.minimum((seconds-t)*80,1)
    return env*(np.sin(phase)+.17*np.sin(phase*2.01))

def place(buf,at,clip):
    i=round(at*RATE)
    buf[i:i+len(clip)]+=clip

@lru_cache(1)
def sounds():
    clock=np.zeros(10*RATE)
    for i in range(10):
        place(clock,i,2600*tone(1050 if i<5 else 1370,.072,63,740))
        if i>=5: place(clock,i+.5,1800*tone(930,.055,72,620))
    join=np.zeros(round(.32*RATE))
    place(join,0,2850*tone(325,.16,9,790))
    place(join,.14,1400*tone(790,.18,17,540))
    reveal=np.zeros(RATE)
    for f,v in [(659,2700),(1318,1150),(1980,470)]:
        place(reveal,0,v*tone(f,.58,6))
    for i,f in enumerate([988,1318]):
        place(reveal,.32+.095*i,2300*tone(f,.55,8))
    win=np.zeros(2*RATE)
    for i,f in enumerate([523,659,784,1046]):
        place(win,.115*i,2500*tone(f,.8,5))
    rng=np.random.default_rng(19)
    for at in rng.uniform(.28,1.87,150):
        t=np.arange(4800)/RATE
        noise=np.diff(rng.normal(size=len(t)+1))
        noise=np.convolve(noise,np.hanning(14),'same')
        clap=noise*np.exp(-t*54)*np.minimum(t*900,1)
        place(win,at,clap*rng.uniform(380,920)*min(1,(1.9-at)*2))
    return {k:v.astype(np.float32) for k,v in dict(clock=clock,join=join,
        pop=3200*tone(490,.115,24,1100),reveal=reveal,win=win).items()}
