#!/usr/bin/env python3
"""Encode one validated sequence to a local H.264 MP4 and decode it again before publishing it locally."""
import argparse
from fractions import Fraction
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from framekit import check, check_scope, load_job, publish, regular, require_complete, scan, sha, specs, summary, write_new

def ffmpeg(arg):
    if arg:
        binary=shutil.which(arg)
        check(binary, '找不到指定的 FFmpeg')
        return binary
    binary=shutil.which('ffmpeg')
    if binary:
        return binary
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError,RuntimeError):
        raise ValueError('请指定 --ffmpeg 或使用支持 libx264 的 FFmpeg')

def pcm_samples(ff,path,duration):
    args=ff+['-i',str(path.resolve()),'-map','0:a:0','-t',str(float(duration)+.2),'-ar','48000','-ac','2','-f','s16le','-']
    size=0
    with subprocess.Popen(args,stdout=subprocess.PIPE) as run:
        for packet in iter(lambda:run.stdout.read(1048576),b''):
            size+=len(packet)
        check(not run.wait(),'音频解码失败')
    return size//4

def verify(ff,path,number,fps,w,h,audio):
    raw=subprocess.check_output(ff+['-i',str(path),'-map','0:v:0','-fps_mode','passthrough','-f','framehash','-hash','sha256','-']).decode()
    header=re.search(r'(?m)^#tb 0:\s*([0-9/]+)',raw)
    dims=re.search(r'(?m)^#dimensions 0:\s*(\d+)x(\d+)',raw)
    rows=[s.split(',') for s in raw.splitlines() if s and s[0]!='#']
    check(header and dims and (int(dims[1]),int(dims[2]))==(w,h),'视频尺寸或时间基异常')
    check(len(rows)==number and all(int(row[2])*Fraction(header[1])==i/fps for i,row in enumerate(rows)),'解码帧数或时间戳不符')
    samples=pcm_samples(ff,path,number/fps) if audio else None
    if audio:
        check(abs(samples-round(number*48000/fps))<=1024,'AAC 时长超出一包容差')
    return dict(size=[w,h],fps=str(fps),decoded_frames=number,unique_frames=len({row[-1] for row in rows}),
                seconds=float(number/fps),decoded_stereo_samples_48k=samples,bytes=path.stat().st_size,sha256=sha(path))

def run(a):
    j=load_job(a.job)
    check(a.out.suffix.lower()=='.mp4' and not a.out.exists() and not a.out.is_symlink(),'请指定全新 .mp4 文件')
    report=a.out.with_suffix('.qa.json')
    check(not report.exists() and not report.is_symlink(),'同名检查记录已存在')
    check(j['channels']==3,'该工具只合成 RGB，请先把透明图层合成到所需背景')
    check('%' not in str(a.frames.resolve()),'序列目录路径不要使用百分号')
    num=len(specs(j))
    fps=Fraction(j['fps'])
    dur=num/fps
    w=a.width or j['width']
    h=round(w*j['height']/j['width']/2)*2
    check(2<=w<=j['width'] and w%2==0 and 2<=h<=j['height'],'请使用偶数宽高，禁止自动放大')
    check(a.budget_mb is None or a.budget_mb>0,'体积上限应大于 0，按十进制 MB 计算')
    limit=int(a.budget_mb*1e6) if a.budget_mb else None
    check(not a.audio or regular(a.audio),'请指定本地音轨')
    check_scope(a.frames,j,specs(j))
    audit=scan(a.frames,j,specs(j));summary(audit);require_complete(audit)
    ff=[ffmpeg(a.ffmpeg),'-nostdin','-v','error','-xerror','-y']
    if a.audio:
        count=pcm_samples(ff,a.audio,dur)
        check(abs(count-round(dur*48000))<=1024,'音轨与时间线长度不一致，请先对齐，工具不会自动裁切或补静音')
    abr=192 if limit else 320
    vbr=int((limit*8/float(dur)/1000)*.935-(abr if a.audio else 0)) if limit else None
    a.out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=a.out.parent) as tmpdir:
        tmp=Path(tmpdir).resolve()
        movie=tmp/'output.mp4'
        pattern=str(a.frames.resolve()/(j['prefix']+'%0'+str(j['digits'])+'d.png'))
        # Absolute local input paths, no overlay layers and no interpolation.
        for attempt in range(3):
            check(not limit or vbr>=100,'预算过小，请降低尺寸或提高预算')
            for pass_id in ([1,2] if limit else [0]):
                cmd=ff+['-framerate',str(fps),'-start_number',str(j['start']),'-i',pattern]
                if a.audio and pass_id!=1:
                    cmd+=['-i',str(a.audio.resolve()),'-map','0:v:0','-map','1:a:0','-c:a','aac','-ar','48000','-ac','2','-b:a',str(abr)+'k']
                else:
                    cmd+=['-map','0:v:0','-an']
                cmd+=['-map_metadata','-1','-t',str(float(dur)),'-vf',f'scale={w}:{h}:flags=lanczos+accurate_rnd:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1',
                     '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
                     '-c:v','libx264','-threads','4','-preset','slow','-profile:v','high','-g',str(max(1,round(2*fps)))]
                if limit:
                    cmd+=['-b:v',str(vbr)+'k','-pass',str(pass_id),'-passlogfile',str(tmp/'stats')]
                else:
                    cmd+=['-crf','15']
                cmd+=(['-f','null',os.devnull] if pass_id==1 else ['-movflags','+faststart',str(movie)])
                subprocess.run(cmd,check=True)
            if not limit or movie.stat().st_size<=limit:
                break
            vbr=int(vbr*limit/movie.stat().st_size*.91)
        check(not limit or movie.stat().st_size<=limit,'三次编码后仍超限，未发布文件')
        result=verify(ff,movie,num,fps,w,h,bool(a.audio))
        result.update(job_sha256=sha(a.job),byte_limit=limit,audio_source_sha256=sha(a.audio) if a.audio else None)
        publish(movie,a.out)
        write_new(report,result)
        print('本地解码通过',result)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('job','frames','out'):
        p.add_argument('--'+key,required=True,type=Path)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--audio',type=Path)
    g.add_argument('--silent',action='store_true')
    p.add_argument('--width',type=int,help='默认使用原宽度')
    p.add_argument('--budget-mb',type=float,help='十进制 MB，使用两遍编码及文件大小复查')
    p.add_argument('--ffmpeg')
    try:
        run(p.parse_args())
    except (KeyError,ValueError,TypeError,ZeroDivisionError,OSError,subprocess.CalledProcessError,OverflowError) as exc:
        sys.exit('停止 · '+str(exc))
