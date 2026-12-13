"""Print 48 kHz film mix with stereo stems. Reference cut and field recordings stay untouched."""
import os
if os.environ.get("ONE_TAKE_AUDIO_WORK") != "1":
    raise SystemExit("Run tools/remix.py in a new output directory. See README.")
from pathlib import Path
import subprocess,json,sys
import numpy as np
import imageio_ffmpeg
from scipy import signal,ndimage
from scipy.io import wavfile
root=Path(__file__).resolve().parent.parent;dest=root/'sound'
qa=root/'production'/'audio';qa.mkdir(exist_ok=True)
rate=48000;n=10*rate
timeline=np.arange(n)/rate
def sound(stem):
    f,y=wavfile.read(dest/(stem+'.wav'))
    assert f==rate and y.shape==(n,2)
    return y.astype(float)/(2**31 if y.dtype.kind=='i' else 1.)
def gain(db):return np.power(10.,db/20.)
def db(x):return 20*np.log10(np.maximum(1.e-10,x))
def ride(points):
    sec,values=np.array(points,dtype=float).T
    return gain(np.interp(timeline,sec,values))[:,None]
def eq(y,freq,dbgain,q=.81):
    g=gain(dbgain/2);w=2*np.pi*freq/rate;co=np.cos(w);a=np.sin(w)/(2*q)
    return signal.lfilter([1+a*g,-2*co,1-a*g],[1+a/g,-2*co,1-a/g],y,axis=0)
def rms(y):return np.sqrt(np.mean(y**2))
def limit(y,ceiling):
    # Linked stereo gain, look-ahead and release. Never raise a quiet sound.
    yr=signal.resample_poly(y,2,1,axis=0)
    high=np.max(abs(yr).reshape(n,4),axis=1)
    points=ndimage.maximum_filter1d(high,size=1729,origin=-170)
    reduction=np.maximum(0,db(points)-ceiling)
    reduction=np.convolve(reduction,np.hanning(727)/np.hanning(727).sum(),mode='same')
    release=ndimage.maximum_filter1d(reduction,size=4700,origin=2310)
    long=signal.fftconvolve(release,np.hanning(3061)/np.hanning(3061).sum(),mode='same')
    return gain(-np.maximum(reduction,long))[:,None]
def meter(y):
    q=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-f','f32le','-ar','48000','-ac','2','-i','-',
        '-af','loudnorm=I=-15:TP=-1.6:LRA=8:print_format=json','-f','null','-'],input=y.astype('<f4').tobytes(),capture_output=True,check=True)
    s=q.stderr.decode();report=json.loads(s[s.rindex('{'):s.rindex('}')+1])
    return {k:float(v) for k,v in report.items() if k in ('input_i','input_tp','input_lra','input_thresh')}
def report(y):
    return dict(meter=meter(y),peak_dbfs=round(float(db(np.max(abs(y)))),3),rms_dbfs=round(float(db(rms(y))),3),
             lr_correlation=round(float(np.corrcoef(y.T)[0,1]),4),per_second_dbfs=[round(float(db(rms(q))),1) for q in np.array_split(y,10)])
def fx():
    # Keep the sound colour in the approved opening. Thin the wash as we rise.
    surf=eq(sound('Laguna_48k'),310,-1.45,.86)
    surf=eq(surf,2750,-1.05,.76)
    surf*=ride([(0,-3.4),(.67,-4.5),(1.25,-3.55),(1.94,-5.2),(3.5,-6.1),(4.47,-8.7),(5.38,-8.45),(5.82,-7.45),(6.52,-7.67),(7.25,-10.4),(8.26,-10.7),(9.33,-6.9),(9.82,-4.95),(10,-4.95)])
    for key,vals in [('04_Gulls',[(0,-6),(1.6,-5),(2.75,1.2),(3.7,0),(5.3,-1.7),(6.4,1.9),(7.4,1.15),(8.9,1.05),(10,-2)]),
                     ('05_Timbers',[(0,2.1),(1.5,2.6),(2.8,2.2),(3.9,-.3),(5.6,-3.),(6.7,1.5),(7.9,0)]),
                     ('06_Rig',[(0,0),(2.6,.95),(4.2,3.4),(5.45,1.85),(6.14,1.6),(7.52,1.1),(8.3,0)]),
                     ('03_Spillways',[(0,-25),(4,-21),(5.6,-9.1),(7,-11),(8.6,-7.5),(10,-7.8)])]:
        surf+=sound(key)*ride(vals)
    detail=sound('08_Foley')*ride([(0,-2),(.88,-1.2),(1.92,-1.25),(2.7,.1),(4,-1.2),(4.96,.2),(5.33,1.55),(5.92,3.2),(6.85,-.85),(7.3,-.4),(8.6,1.1)])
    return surf,detail
if __name__=='__main__':
    field,detail=fx()
    if '--review' in sys.argv:
        out=field+detail
        wavfile.write(qa/'FX_test.wav',rate,out.astype('<f4'))
        print(report(out));sys.exit()
    score=sound('07_Score')
    score*=ride([(0,-1.5),(.87,-.3),(2.01,.55),(3.85,-.35),(4.65,-1.05),(5.62,-2.45),(6.61,-.95),(7.92,.58),(8.24,1.14),(9.65,.09)])
    # Preserve 1:1 summing of the final stems by applying the same gain to all inputs.
    buses={'Ambience':field,'Details':detail,'Music':score}
    mix=field+detail+score
    before=meter(mix);trim=-15.25-before['input_i']
    for _ in range(3):
        g=gain(trim)*limit(mix*gain(trim),-1.91)
        info=meter(mix*g)
        if abs(info['input_i']+15.25)<.10:break
        trim+=np.clip((-15.25-info['input_i']),-.65,.65)
    folder=dest/'Prints';folder.mkdir(exist_ok=True)
    signals=[]
    data={'premaster':before,'trim_db':round(float(trim),4),'max_reduction_db':round(float(trim-db(g.min())),4),'stems':{}}
    for name,v in buses.items():
        stem=(v*g).astype('<f4')
        data['stems'][name]=report(stem);signals.append(stem.astype(float))
        wavfile.write(folder/(name+'.wav'),rate,stem)
    final=sum(signals)
    data.update(final=report(final),samples_per_channel=n,rate=rate,channels=2)
    assert abs(final).max()<.90 and np.isfinite(final).all() and abs(final[[0,-1]]).max()<.0001
    wavfile.write(dest/'Film_48k.wav',rate,np.rint(final*2147483647).astype('<i4'))
    assert np.max(abs(sound('Film_48k')-final))<1.e-8
    (qa/'mix.json').write_text(json.dumps(data,indent=2))
    print(data['final'], 'gain reduction',data['max_reduction_db'])
