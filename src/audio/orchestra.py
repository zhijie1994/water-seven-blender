"""Small sample player for this score. Original samples and their source/tuning data are in assets/score."""
import os
if os.environ.get("ONE_TAKE_AUDIO_WORK") != "1":
    raise SystemExit("Run tools/remix.py in a new output directory. See README.")
import hashlib, json, warnings
import numpy as np
from scipy import signal
from scipy.io import wavfile
from pathlib import Path
from functools import lru_cache
from mix import rate,n,eq,gain,db,rms,root,timeline,qa,ride,meter
folder=root/'assets'/'score'
bank=json.loads((folder/'samples.json').read_text())['instruments']
fs=rate
stereo=np.zeros((n,2),float)
def readpitch(p):
    if not isinstance(p,str):return p
    return (int(p[-1])+1)*12+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[p[0]]+int('#' in p)-int('b' in p)
def smooth(x):return np.sin(.5*np.pi*np.clip(x,0,1))**2
def hb(y,freq):return signal.sosfilt(signal.butter(2,freq,fs=fs,output='sos',btype='high'),y,axis=0)
def lp(y,freq):return signal.sosfilt(signal.butter(2,freq,fs=fs,output='sos'),y,axis=0)
@lru_cache(maxsize=35)
def getfile(fname):
    path=folder/fname
    meta=next(it for it in bank if it['file']==fname)
    assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['sha256']
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        rate0,au=wavfile.read(path)
    x=au.astype(float)/(1<<(au.itemsize*8-1)) if au.dtype.kind=='i' else au.astype(float)
    if x.ndim==1:x=np.stack([x,x],axis=1)
    if rate0!=fs:
        divisor=np.gcd(fs,rate0)
        x=signal.resample_poly(x,fs//divisor,rate0//divisor,axis=0,window=('kaiser',8.5))
    x=signal.sosfilt(signal.butter(2,26,fs=fs,btype='high',output='sos'),x,axis=0).astype('f4')
    return x
def sampler(ins,pitch,dur,cent,bright,dynamic,offset):
    choices=[z for z in bank if z['instrument']==ins]
    if not choices:raise LookupError(ins)
    def loss(o):
        cost=abs(o.get('midi',pitch)-pitch)
        if ins=='horn':
            # Quiet attack on the approach. Stronger attack over the city.
            if ('_v2_' in o['file'])!=bright:cost+=1.9
        return cost
    note=min(choices,key=loss)
    raw=getfile(note['file'])
    value=note.get('midi',pitch)+.92*(note.get('tuned',pitch)-note.get('midi',pitch))
    ratio=2**((pitch-value+cent/100.)/12.)
    start=max(0.,note['onset']-.011+offset)
    ix=start*fs+np.arange(round(fs*dur))*ratio
    # Four-point Hermite interpolation, two-channel phase locking.
    ix=np.clip(ix,1,len(raw)-3.01)
    j=ix.astype('i4');k=(ix-j)[:,None]
    a,b,c,d=raw[j-1],raw[j],raw[j+1],raw[j+2]
    sig=b+.5*k*(c-a+k*((2*a-5*b+4*c-d)+k*(3*(b-c)+d-a)))
    size=int(.055*fs)
    if len(sig)>=size:
        levels=np.mean(sig[:len(sig)//size*size].reshape((-1,size*2))**2,axis=1)**.5
        ref=max(np.percentile(levels,83),np.max(levels)*.66)
    else:ref=rms(sig)
    sig/=max(ref,1.e-9)
    if dynamic>0:sig=eq(sig,3800,-dynamic,.7)
    return note,sig
# Relative positions as heard from the centre stalls. The wind and strings have independent room sends.
stage={
 'violin':(-.49,.84,.33),'viola':(-.12,.73,.33),'cello':(.34,.86,.37),
 'horn':(-.20,.61,.51),'flute':(.13,.48,.46),'harp':(.32,.87,.34),'bell':(-.38,.49,.53),
 'drum':(.04,.72,.53),'drumpp':(-.12,.59,.52),'metal':(-.31,.79,.43),'roll':(.33,.80,.42)}
family={'violin':'Strings','viola':'Strings','cello':'Strings','horn':'Horns','flute':'Flute','harp':'Harp','bell':'Chimes','drum':'Percussion','drumpp':'Percussion','roll':'Percussion','metal':'Percussion'}
class Desk:
    def __init__(self):
        self.direct={key:stereo.copy() for key in sorted(set(family.values()))}
        self.send=stereo.copy();self.lines=[];self.rng=np.random.default_rng(7619)
    def hit(self,ins,when,pitch,length,level,*,attack=.016,release=.12,end=None,side=None,bright=False,offset=0.,human=.009,shade=0.,wet=1.,cent=0.,dynamic=None):
        r=self.rng
        p=readpitch(pitch)
        pan,width,reverb=stage[ins]
        place=pan if side is None else side
        onset=when+r.uniform(-human,human)
        vibrato=r.normal(0,.95 if ins in ('cello','viola','violin','horn','flute') else .38)
        meta,w=sampler(ins,p,length,cent+vibrato,bright,shade,offset)
        t=np.arange(len(w))/fs
        gate=smooth(t/attack)*smooth((length-t)/release)
        if end is not None:gate*=gain(end*t/length)
        if dynamic is not None:gate*=gain(np.interp(t/length,*np.array(dynamic).T))
        # Normalize stage balance even when a sample has built-in microphone panning.
        levels=np.sqrt((w**2).mean(axis=0))
        w*=np.sqrt(np.mean(levels**2))/np.maximum(levels,1.e-5)
        ms=w.mean(axis=1)[:,None]
        w=ms+(w-ms)*width
        w*=np.sqrt([1-place,1+place])
        w*=gate[:,None]*gain(level+r.normal(0,.29))
        start=round(onset*fs);l=max(0,start);h=min(n,start+len(w))
        if h<=l:return
        seg=w[l-start:h-start]
        self.direct[family[ins]][l:h]+=seg
        self.send[l:h]+=seg*reverb*wet
        self.lines.append(dict(instrument=ins,beat=round(when,4),sec=round(onset,5),duration=round(length,4),key=p,level=level,file=meta['file']))
    def mix(self):
        dry=sum(self.direct.values())
        room=space(self.send)
        # Tone shaping before the dialogue-free master bus.
        y=dry+room
        y=hb(y,36)
        y=eq(y,258,-1.13,1.15);y=eq(y,2760,-1.29,.69);y=eq(y,8600,.85,1.1)
        y=lp(y,16900)
        y*=smooth(timeline/.018)[:,None]*smooth((10-timeline)/.575)[:,None]
        return y
def space(src):
    """Two microphone positions with fractional early wall taps and decorrelated high-frequency decay."""
    rng=np.random.default_rng(641)
    first=stereo.copy();late=stereo.copy()
    for ms,vol,side in [(17,.48,0),(25,.412,1),(31,.31,1),(43,.29,0),(53,.22,1),(65,.2,0),(78,.12,1),(95,.073,0)]:
        for ch in [0,1]:
            lag=round((ms+rng.uniform(-1.7,1.7))*fs/1000)
            first[lag:,ch]+=vol*src[:-lag,(ch+side)%2]
    t=np.arange(round(fs*2.36))/fs
    for ch in (0,1):
        noise=rng.normal(size=len(t))
        env=smooth((t-.029)/.067)
        tail=env*(np.exp(-6.91*t/1.96)*lp(noise,3250)+.72*np.exp(-6.91*t/1.15)*noise+.55*np.exp(-6.91*t/2.23)*lp(noise,1130))
        tail=hb(tail,130)
        tail*=1/np.sqrt(np.sum(tail**2))
        signal0=.77*src[:,ch]+.29*src[:,1-ch]
        late[:,ch]=signal.fftconvolve(signal0,tail,mode='full')[:n]
    early=lp(hb(first,130),7900)
    late*=rms(src)/max(1.e-8,rms(late))
    return .51*early+.89*late
