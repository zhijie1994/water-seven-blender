"""Six stems in stereo. Sounds are printed synchronously to an exact 480,000 samples."""
import os
if os.environ.get("ONE_TAKE_AUDIO_WORK") != "1":
    raise SystemExit("Run tools/remix.py in a new output directory. See README.")
import subprocess, numpy as np
from scipy import signal
from scipy.io.wavfile import write
import imageio_ffmpeg
from pathlib import Path
base=Path(__file__).resolve().parents[1]
rng=np.random.default_rng(41634)
fs=48000;n=fs*10
t=np.arange(n)/fs
def read(source,start=0,duration=10):
 cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-ss',str(start),'-i',str(base/'assets'/source),'-t',str(duration),'-ar',str(fs),'-ac','1','-f','f32le','-']
 return np.frombuffer(subprocess.check_output(cmd),'<f4').astype(float)
def sw(a,b,f):return a+(b-a)*f
def norm(x):return x/(np.sqrt((x*x).mean())+1.e-9)
def band(x,lo,hi):return signal.sosfilt(signal.butter(3,(lo,hi),fs=fs,btype='band',output='sos'),x)
def noise(lo,hi,l=n):return norm(band(rng.normal(size=l),lo,hi))
def env(pts):return np.interp(t,*np.array(pts).T)
def pan(x,p=0):return np.stack([x*np.sqrt((1-p)*.5),x*np.sqrt((1+p)*.5)],axis=1)
def pulse(tt,c,w):return np.exp(-((tt-c)/w)**2)
def attack(x,a=.025,b=.034):
 z=np.arange(len(x))/fs
 return x*np.minimum(1,z/a)*np.minimum(1,(z[-1]-z)/b)
def place(arr,x,start,p,amount):
 j=round(start*fs);stop=min(n,j+len(x));arr[j:stop]+=pan(attack(x[:stop-j],.042,.088)*amount,p)
# Move lens away from closely recorded slaps along the quay.
surf=np.zeros((n,2))
for off,side,v in [(20.73,-.61,.77),(61.8,.78,.62),(241.4,.04,.41)]:
 w=read('Waves.ogg',off,10.1)[:n]
 w=norm(band(w,90,7400))
 surf+=pan(w*v*env([(0,1.1),(1.15,1.3),(2.9,.72),(5.16,.41),(7.0,.32),(10,.23)]),side)
wind=np.zeros_like(surf)
for p in (-.73,.73):
 w=noise(74,478)*.57+noise(320,1720)*.174+noise(2140,6800)*.048
 e=.378+.14*np.sin(2.7*t+p)+.39*pulse(t,4.3,.75)+.29*pulse(t,5.45,.92)+.49*pulse(t,7.5,1.22)+.37*pulse(t,8.9,1.41)
 wind+=pan(w*e,p)
# Diffuse distant race with a bath of actual water under soft filtered noise.
falls=np.zeros_like(surf)
for p,offset in [(-.92,176),(.46,195)]:
 v=norm(band(read('Waves.ogg',offset,10.2)[:n],125,2710))
 f=.29*noise(66,810)+.32*noise(430,3550)+.1*noise(1100,5400)+.22*v
 falls+=pan(f*env([(0,.18),(3.3,.23),(5.54,.73),(6.24,.78),(7.7,.55),(10,.62)]),p)
birds=np.zeros_like(surf)
for start,src,dur,side,gain in [(.43,6.025,1.345,.57,.19),(2.75,9.218,1.2,-.5,.095),(5.69,12.05,1.609,-.32,.186),(7.5,7.61,1.74,.47,.145)]:
 b=norm(band(read('Gull_1.ogg',src,dur),470,6200))
 place(birds,b,start,side,gain)
 place(birds,band(b,600,3100),start+.145,-side,gain*.185)
timber=np.zeros_like(surf)
for moment,dur,f0,side in [(1.1,.73,121,-.57),(2.68,.8,99,.12),(3.9,.37,167,.58),(5.3,.88,83,.43),(6.84,.41,138,-.61)]:
 l=int(fs*dur);z=np.arange(l)/fs;u=z/dur
 mod=(1+.135*np.sin(1.68*np.pi*u)+.017*noise(15,25,l))
 ph=np.cumsum(f0*mod/fs)
 stick=(np.maximum(0,np.cos(2*np.pi*ph))**12)
 sig=band((stick-stick.mean())*(.82+.22*noise(9,46,l)),76,1100)
 reson=0
 for freq,amp in [(174,.4),(264,.75),(438,.5),(730,.16)]:
  a,b=signal.iirpeak(freq,8,fs=fs);reson+=amp*signal.lfilter(a,b,sig)
 crack=norm(reson)*.79+noise(110,635,l)*.18+noise(910,1480,l)*.044
 place(timber,crack*np.sin(np.pi*u)**1.7*(.67+.32*np.cos(3*np.pi*u)),moment,side,.68)
rig=np.zeros_like(surf)
for start,dur,side in [(.788,.45,-.66),(1.835,.67,-.48),(2.64,.47,.51),(3.996,.66,.18),(5.088,1.08,-.68),(6.82,.617,.5)]:
 z=np.arange(int(dur*fs))/fs;L=len(z)
 fr=42+31*np.sin(np.pi*z/dur)+7*noise(4,12,L)
 r=np.maximum(0,np.cos(np.cumsum(2*np.pi*fr/fs)))**3
 slip=.77*noise(338,2659,L)+.23*noise(1035,4970,L)
 place(rig,(r+.16)*slip*np.sin(np.pi*z/dur)**1.24,start,side,.52)
 for dx in rng.uniform(.024,.34,3):
  z0=np.arange(fs//3)/fs;f=162+rng.uniform(-23,43)
  knock=(np.sin(2*np.pi*f*z0)+.75*np.sin(2*np.pi*f*2.07*z0)+.2*noise(1370,4120,len(z0)))*np.exp(-29*z0)
  place(rig,knock,start+dx,side,.77)
# Late arrivals across the port
tracks=[('01_Wash',surf),('02_Wind',wind),('03_Spillways',falls),('04_Gulls',birds),('05_Timbers',timber),('06_Rig',rig)]
mix=np.zeros_like(surf)
fade=env([(0,0),(.065,1),(9.71,1),(10,0)])[:,None]
for label,x in tracks:
 mix+=x*fade
 write(base/'sound'/(label+'.wav'),fs,(.134*x*fade).astype('<f4'))
for lag,vol in [(1173,.153),(2348,.108),(4688,.047),(6168,.031)]:
 mix[lag:]+=mix[:-lag,::-1]*vol
mix=np.tanh(mix*.207);mix=signal.sosfilt(signal.butter(2,48,fs=fs,btype='high',output='sos'),mix,axis=0)
mix*=.806/np.max(np.abs(mix));mix*=fade
print('samples',mix.shape,'peak',np.max(np.abs(mix)),'RMS',20*np.log10(np.std(mix)))
write(base/'sound'/'Laguna_48k.wav',fs,(mix*2147483647).astype('<i4'))
