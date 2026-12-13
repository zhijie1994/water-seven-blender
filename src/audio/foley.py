"""Harbour close effects, 10 s / 48 kHz. Procedural hits, transients, resonances and stereo motion."""
import os
if os.environ.get("ONE_TAKE_AUDIO_WORK") != "1":
    raise SystemExit("Run tools/remix.py in a new output directory. See README.")
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
root=Path(__file__).resolve().parents[1]
rate=48000
duration=10
rng=np.random.default_rng(64813)
track=np.zeros((duration*rate,2))
def band(y,lo,hi,order=3):
    return signal.sosfilt(signal.butter(order,[lo,hi],btype='bandpass',fs=rate,output='sos'),y)
def noise(t,lo,hi):
    sig=band(rng.standard_normal(len(t)),lo,hi)
    return sig/(np.std(sig)+1e-10)
def ticks(dur):return np.arange(round(rate*dur))/rate
def emit(time,y,pan,amplitude,spread=0.):
    # fractional power pan + listening delay on the far side
    pan0=float(np.mean(pan))
    start=round(rate*time)
    y=y/(np.max(np.abs(y))+1e-9)
    y*=np.minimum(1,np.arange(len(y))[::-1]/380)
    for side,s in enumerate((-1,1)):
        delay=max(0,round(-pan0*s*rate*.00056))
        q=y*amplitude*np.sqrt(.5+.496*s*np.asarray(pan))
        track[start+delay:start+delay+len(q),side]+=q
def resonator(at,freq,side,level,texture='oak'):
    if texture=='oak':
        partials=[(1,.93,.029),(1.53,.84,.028),(2.36,.40,.018),(3.44,.29,.012),(6.8,.13,.021)]
        attack=.00049;rasp=.68
    elif texture=='brass':
        partials=[(1,.77,.109),(1.45,.67,.051),(2.16,.51,.065),(3.365,.32,.052),(4.4,.17,.041)]
        attack=.00033;rasp=.45
    else:
        partials=[(1,.77,.047),(1.83,.55,.072),(2.8,.75,.043),(3.24,.28,.046),(4.78,.34,.024)]
        attack=.00024;rasp=.3
    t=ticks(.49)
    sonic=sum(amp*np.sin(2*np.pi*freq*f*t+rng.uniform(-np.pi,np.pi))*np.exp(-t/tau) for f,amp,tau in partials)
    obj=(sonic+rasp*noise(t,680,7940)*np.exp(-t/.0038))*(1-np.exp(-t/attack))
    emit(at,obj,side,level)
def cloth(when,seconds,lpos,rpos,level,hertz,sort='sail'):
    t=ticks(seconds);x=t/seconds
    var=noise(t,10,34)
    flap=np.zeros(len(t))
    for hit,weight in [(0.18,.58),(.43,1),(.71,.57),(.88,.38)]:
        k=(x-hit)*seconds
        flap+=weight*np.exp(-np.maximum(k,0)/.047)*np.clip(k/.009,0,1)
    amp=np.sin(np.pi*x)**1.51
    rumble=noise(t,hertz*.5,hertz*1.8)
    canvas=noise(t,hertz*2.23,hertz*5.18)
    sibilance=noise(t,1750,9130)
    if sort=='sail':
        y=((.78*rumble+.33*canvas)*(.36+flap*2.58)+(.24*canvas+.13*sibilance)*(1+var*.17))*amp
    else:
        y=noise(t,hertz*.59,920)*amp+(.29*canvas+.158*sibilance)*amp**3*(1+var*.08)
    emit(when,y,lpos+(rpos-lpos)*x,level)
# Light rattle of the mooring block and a spill of trapped air alongside the hull.
for a,f,s,v in [(.695,725,-.66,.057),(.772,996,-.61,.034),(1.925,665,-.22,.101),(2.06,1620,-.32,.034),
               (3.33,890,.29,.066),(3.38,795,.35,.036),(4.31,1044,.48,.074),(6.63,1176,-.58,.057)]:
    resonator(a,f,s,v,'brass')
for a,f,s,v in [(.663,214,-.59,.113),(.764,225,-.62,.074),(1.92,155,-.4,.234),(2.037,186,-.28,.13),
                (3.28,233,.35,.165),(3.432,230,.27,.079),(4.52,204,.11,.16),(4.59,240,-.06,.071),
                (6.42,181,-.4,.11),(6.56,222,-.23,.165),(7.36,135,.25,.119),(7.58,145,.24,.038),
                (8.54,213,-.48,.054)]:
    resonator(a,f,s,v)
for count,origin,side in [(25,.27,.38),(15,1.28,-.31),(13,2.34,.63)]:
    for _ in range(count):
        t=ticks(.084);f=rng.uniform(905,3250)
        y=(np.sin(2*np.pi*f*(t+1.6*t*t))+.54*noise(t,1550,9800))*(1-np.exp(-t/.0015))*np.exp(-t/rng.uniform(.003,.01))
        emit(origin+rng.exponential(.115),y,rng.uniform(side-.22,side+.22),rng.uniform(.006,.031))
# Low, irregular canvas snaps. Direction reverses as the camera backs away.
cloth(2.64,.74,.71,-.19,.166,147)
cloth(3.62,.53,.28,-.56,.113,184)
cloth(4.27,.61,.48,-.58,.225,131)
cloth(4.773,.398,.82,-.88,.241,175,'air')
cloth(5.096,.22,.43,-.67,.073,188,'air')
# China on wood, two very small contacts when the dining table fills the bottom edge.
resonator(5.591,496,.14,.058,'oak')
for a,f,s,v in [(5.605,1461,.18,.099),(5.676,1957,.15,.045),(5.845,1446,.08,.032),(5.889,2069,.082,.021)]:
    resonator(a,f,s,v,'china')
cloth(6.253,.315,-.48,.68,.095,202,'air')
cloth(6.613,.661,-.79,.69,.234,123,'air')
cloth(6.936,.673,-.45,.64,.212,149)
cloth(7.503,.525,.06,.64,.095,133)
# Reflections from the gunwale, stone quay and nearby warehouse.
dry=track.copy()
for ms,gain in [(14.5,.159),(22,.165),(58,.092),(81,.057),(139,.048)]:
    m=round(ms*rate/1000)
    track[m:]+=signal.sosfilt(signal.butter(2,4550,fs=rate,output='sos'),dry[:-m,::-1],axis=0)*gain
track=signal.sosfilt(signal.butter(2,66,fs=rate,btype='high',output='sos'),track,axis=0)
print('peak',abs(track).max(),'rms',np.std(track))
wavfile.write(root/'sound'/'08_Foley.wav',rate,track.astype('<f4'))
