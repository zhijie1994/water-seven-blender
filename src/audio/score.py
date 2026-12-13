"""Quayside at 06:41. An original 6/8 miniature for harp, winds and chamber strings."""
import os
if os.environ.get("ONE_TAKE_AUDIO_WORK") != "1":
    raise SystemExit("Run tools/remix.py in a new output directory. See README.")
from orchestra import *
import sys
# m.1 D(add9)   m.2 Gmaj7   m.3 Bm7   m.4 G6/9   m.5 A7sus-A   m.6 D(add9)
# 75 dotted crotchets/minute (112.5 quarter notes/minute). s0 at the first low string.
s0=.214
eighth=60./(3*75)
def when(bar,pulse=0.):return s0+(6*bar+pulse)*eighth
desk=Desk()
available=set(x['instrument'] for x in bank)
workprint='--workprint' in sys.argv
def note(ins,*a,**kw):
    if workprint and ins not in available:return
    desk.hit(ins,*a,**kw)
def string(voice,bar,pulse,pitch,length,db0,db1,side=None,pre=.125,rel=.275,**kw):
    duration=length*eighth
    att=min(.20,duration*.45)
    note(voice,when(bar,pulse)-pre,pitch,duration+pre+rel*.72,db0,attack=att,release=rel,end=db1-db0,side=side,human=.012,**kw)
def pluck(bar,pulse,pitch,level,dur=1.77,accent=0):
    note('harp',when(bar,pulse),pitch,dur,level-1.55,attack=.0014,release=dur*.30,
         side=.23+.13*(readpitch(pitch)-64)/16,human=.010,cent=accent,shade=1.,wet=1.14)
def wind(ins,bar,pulse,pitch,units,level,diff=0,side=None,firm=False,leg=False,**kw):
    length=units*eighth
    pre=.05 if ins=='flute' else .067
    if leg:pre+=.035
    rel=.118 if ins=='flute' else .158
    note(ins,when(bar,pulse)-pre,pitch,length+pre+rel*.76,level,attack=pre*(1.26 if leg else .85),
         release=min(rel,.55*length),end=diff,side=side,bright=firm,offset=.11 if leg else 0.,human=.006,**kw)
# Lower strings open on a single fifth. Bow changes and the melodic response fall between beats.
string('cello',0,0,'D2',5.98,-39,-30,pre=.15,rel=.38)
string('cello',0,.9,'A2',4.96,-43,-32,side=.40)
string('viola',0,1.5,'D4',8.95,-45,-33,side=-.05,pre=.20,rel=.43)
string('violin',0,2.3,'F#4',6.51,-46,-34,pre=.16,rel=.48)
string('violin',0,3.45,'A4',2.45,-40,-35,side=-.36)
for bar,low,fifth,lv in [(1,'G2','D3',-28.5),(2,'B2','F#3',-27.4),(3,'G2','D3',-31),(4,'A2','E3',-29.4)]:
    string('cello',bar,0,low,5.68,lv,lv+(-2 if bar!=4 else 5.6),side=.29,rel=.34)
    string('cello',bar,.08,fifth,4.98,lv-5,lv-5,side=.49,offset=.25,rel=.33)
    # mezzopiano re-bow on the second dotted beat
    string('cello',bar,3.02,low,1.72,lv-6.8,lv-11,side=.14,offset=.68,pre=.053,rel=.154)
string('violin',1,0,'B4',3.,-33.2,-31.8,side=-.38)
string('violin',1,3,'A4',2.88,-33.5,-31.,side=-.38)
string('viola',1,2.81,'G3',3.13,-33,-32)
string('viola',2,0,'D4',5.97,-31,-32)
string('viola',2,0,'B3',5.78,-35,-34,side=.15)
string('violin',2,0,'F#4',5.69,-31,-29.8,side=-.37)
string('violin',2,.04,'A4',3.77,-35,-32.6,side=-.58,offset=.30)
string('violin',2,3.90,'B4',1.88,-34,-31.5,side=-.57)
string('viola',3,0,'G3',5.73,-35.6,-33)
string('viola',3,0,'B3',5.81,-33.8,-31.8,side=.08)
string('violin',3,.02,'D4',5.73,-32,-34.4)
string('violin',3,.88,'E4',4.75,-38,-34,side=-.37)
string('violin',3,3.20,'B4',2.6,-40,-31,side=-.65)
string('viola',4,.0,'A3',5.86,-32,-27.3)
string('viola',4,.0,'E4',5.81,-34,-29,side=.07)
string('violin',4,0,'D5',2.87,-33,-29.2)
string('violin',4,3.,'C#5',2.9,-29.9,-27.5)
string('violin',4,0,'G4',3.1,-36,-31.5,side=-.31)
string('violin',4,3.1,'A4',2.93,-31,-28,side=-.31)
# A widely spaced D major chord. Lower players lift the bow before the flute decays.
for ins,tone,level,side,length in [('cello','D2',-24,.25,4.10),('cello','A2',-28,.45,4.43),('viola','D4',-30.7,.08,4.15),
                            ('viola','A3',-32,-.04,4.27),('violin','F#4',-28.1,-.29,4.57),('violin','A4',-30.2,-.54,4.46),
                            ('violin','D5',-28.6,-.65,4.37)]:
    string(ins,5,.02,tone,length,level,level-6.4,side=side,rel=.55,pre=.093,offset=.045)
# Harp answers the bowing with broken, slightly swung sixths and offbeat high strings.
for bar,items in enumerate([
    [(1.9,'A3',-34),(2.86,'D4',-30.7),(3.94,'E4',-31.8),(4.97,'F#4',-29.2)],
    [(0,'G3',-27),(.95,'D4',-29.2),(2.02,'B4',-32.3),(3,'A4',-29.6),(4.12,'D4',-33),(5.04,'B3',-33)],
    [(0,'B2',-25.6),(.97,'F#3',-29.8),(2,'D4',-28.6),(2.98,'F#4',-30),(4.92,'A4',-32)],
    [(0,'G3',-27),(.92,'D4',-30.0),(1.95,'B4',-30),(3.08,'A4',-29.6),(4.08,'G4',-31),(4.93,'D4',-32)],
    [(0,'A2',-26),(.99,'E3',-29.6),(2.01,'A3',-29),(3,'C#4',-29.2),(3.78,'E4',-30.1),(4.48,'A4',-29.8),(4.98,'C#5',-30.4),(5.51,'E5',-32)],
    [(0,'D3',-25.6),(.125,'A3',-29),(.25,'D4',-28.2),(.39,'F#4',-27.8),(.53,'A4',-29.6),(.68,'D5',-29.3),(1.04,'A5',-34)]
]):
    for pulse,tone,level in items:pluck(bar,pulse,tone,level,dur=1.78 if bar!=4 else 1.02)
# Exposed solo: leap up a fourth, resolving in steps. Return of the call, answered by the horn.
for bar,part in [
 (0,[(4.1,'A4',1.75,-33.5,4.5)]),
 (1,[(.0,'D5',2.66,-26.9,.8),(2.93,'E5',.94,-28.4,.15),(3.93,'D5',1.9,-27.5,-2.)]),
 (2,[(0,'B4',2.81,-26.6,-1.),(3.18,'A4',1.69,-29,-2.)]),
 (3,[(.02,'G4',1.93,-29.1,-.7),(2.12,'B4',.89,-30.5,0),(3.06,'D5',2.46,-28.9,-.5)]),
 (4,[(0,'E5',2.6,-28,1.5),(3.05,'A5',1.74,-29,1.8),(5.02,'G5',.91,-30.7,0)]),
 (5,[(0,'F#5',2.74,-27.4,-2.),(2.89,'E5',.8,-31,-.3),(3.74,'D5',1.69,-29,-7)])]:
    for index,(pulse,pitch,length,level,db1) in enumerate(part):
        wind('flute',bar,pulse,pitch,length,level,db1,side=.105,leg=index>0,shade=2.25)
wind('horn',1,0,'G3',3.,-34,2,shade=2.)
wind('horn',1,3.05,'A3',2.75,-34,3,leg=True)
wind('horn',2,0,'B3',3.73,-28,1,firm=True,side=-.14)
wind('horn',2,4.02,'F#3',1.86,-31,-1,leg=True)
wind('horn',3,0,'G3',2.67,-33,-1)
wind('horn',3,4.06,'D4',1.87,-34,3.5,leg=True)
wind('horn',4,0,'A3',2.95,-28.5,2.,firm=True)
wind('horn',4,3,'C#4',2.95,-26.7,2.6,firm=True,leg=True)
wind('horn',4,2.9,'E3',2.88,-33,2.1,firm=True,side=.17)
wind('horn',5,0,'D4',4.46,-24.1,-5.,firm=True)
wind('horn',5,0,'F#3',4.24,-31.5,-6.7,firm=True,side=.14)
wind('horn',5,.03,'A3',4.11,-31.8,-6.8,side=-.39,leg=True)
# Glints and low drum strokes remain part of the music.
for bar,pulse,pitch,vol in [(1,.04,'D6',-42),(3,2.03,'B5',-43),(5,.70,'D6',-39.6),(5,3.72,'D6',-46)]:
    note('bell',when(bar,pulse),pitch,1.5,vol,attack=.0014,release=.55,shade=4.5,wet=1.42)
for bar,pulse,name,vol in [(1,0,'drumpp',-31.8),(2,0,'drumpp',-32.7),(4,0,'drumpp',-32.),(4,3.,'drumpp',-33.6),(4,4.93,'drumpp',-36.6),(5,0,'drum',-25.1)]:
    note(name,when(bar,pulse)-.002,0,1.25,vol,attack=.0012,release=.4,human=.003)
note('metal',when(1,.04),0,1.95,-44.7,attack=.013,release=.69,human=.002,shade=3)
note('roll',when(5)-2.02,0,3.65,-38,attack=1.48,release=.91,offset=1.683,human=.002,shade=1.)
note('metal',when(5,.04),0,1.72,-41.,attack=.009,release=.79,human=.002,shade=1.7)
sound=desk.mix()
global_level=-16.35-meter(sound)['input_i']
sound*=gain(global_level)
print('gain',global_level,'peak',abs(sound).max(),'notes',len(desk.lines),'loudness',meter(sound),flush=True)
for part,y in desk.direct.items():
    print(part,round(float(db(rms(y*gain(global_level)))),1),flush=True)
assert np.isfinite(sound).all() and abs(sound).max()<.997
events={'title':'Quayside at 06:41','signature':'6/8','dotted_quarter_bpm':75,'origin_sec':s0,'sample_rate':rate,
        'notes':sorted(desk.lines,key=lambda row:row['sec']),'level_adjustment_db':global_level}
if workprint:
    wavfile.write(qa/'cue.wav',rate,sound.astype('<f4'))
else:
    wavfile.write(root/'sound'/'07_Score.wav',rate,sound.astype('<f4'))
    (root/'sound'/'Score_events.json').write_text(json.dumps(events,indent=1))
    (qa/'score_meter.json').write_text(json.dumps(dict(score=meter(sound),count=len(desk.lines),sample_files=sorted(set(q['file'] for q in desk.lines))),indent=1))
