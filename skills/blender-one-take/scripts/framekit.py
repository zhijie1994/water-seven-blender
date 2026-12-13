#!/usr/bin/env python3
"""Plan, inspect and reunite a PNG sequence. No Blender API, external libraries or network."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from fractions import Fraction

def check(value, explanation):
    if not value:
        raise ValueError(explanation)

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(2**20), b''):
            h.update(b)
    return h.hexdigest()

def regular(p):
    return p.is_file() and not p.is_symlink()

def publish(tmp, dest):
    """Never clobber a different file. Temporary file lives on the same filesystem."""
    check(not dest.is_symlink() and not dest.exists(), f"目标已存在，未覆盖 {dest.name}")
    try:
        os.link(tmp, dest)
    except FileExistsError:
        raise
    except OSError:
        # exFAT and some network disks have no hard links.
        with tmp.open('rb') as src, dest.open('xb') as dst:
            shutil.copyfileobj(src, dst, length=2**20)
    check(sha(tmp) == sha(dest), f"复制后校验失败 {dest.name}")

def write_new(path, obj):
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as td:
        tmp = Path(td) / 'checked.json'
        tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        publish(tmp, path)

def specs(j):
    check(j['schema'] == 'one-take-png-1', '清单版本不兼容')
    for key in ('start','end','width','height','bits','channels','digits'):
        check(type(j.get(key)) is int, '需要整数 '+key)
    check(1 <= j['start'] <= j['end'] <= 999999 and j['end']-j['start']<100000, '只支持正整数帧，每批最多十万帧')
    check(1 <= j['width'] <= 16384 and 1 <= j['height'] <= 16384, '宽高应在 1–16384 之间')
    check(j['channels'] in (3,4) and j['bits'] in (8,16), '仅支持 RGB / RGBA 的 8 位或 16 位 PNG')
    check(len(str(j['end'])) <= j['digits'] <= 8, '帧号位数不足或超过 8')
    check(isinstance(j['prefix'],str) and re.fullmatch(r'[A-Za-z0-9_-]{1,64}',j['prefix']), '前缀仅用英文字母、数字、下划线和短横线')
    check(isinstance(j['fps'],str) and 0 < Fraction(j['fps']) <= 1000, '帧率应为正数，例如 24 或 24000/1001')
    check(re.fullmatch('[a-f0-9]{64}',j['blend_sha256']), '工程 SHA-256 无效')
    return list(range(j['start'], j['end']+1))

def validate(j):
    numbers = specs(j)
    check(isinstance(j['todo'],list) and all(type(f) is int for f in j['todo']), '任务帧号异常')
    check(j['todo'] == sorted(set(j['todo'])), '任务帧号重复或乱序')
    check(isinstance(j['kept'],dict) and all(re.fullmatch('[a-f0-9]{64}',v) for v in j['kept'].values()), '留存帧摘要异常')
    check(not set(j['kept']) & set(map(str,j['todo'])) and
          set(j['kept']) | set(map(str,j['todo'])) == set(map(str,numbers)), '任务清单没有准确覆盖全片')
    return j

def load_job(p):
    return validate(json.loads(p.read_text(encoding='utf-8-sig')))

def filename(j,f):
    return j['prefix'] + str(f).zfill(j['digits']) + '.png'

def probe(p,j,f):
    """Verify all chunk CRCs, dimensions, filter bytes and decompressed scanline counts."""
    check(regular(p), f"缺文件或符号链接 {p.name}")
    h = hashlib.sha256()
    with p.open('rb') as fp:
        def take(n):
            b = fp.read(n)
            check(len(b)==n, 'PNG 文件截断')
            h.update(b)
            return b
        check(take(8)==b'\x89PNG\r\n\x1a\n', '无效 PNG 签名')
        first = True
        infl = zlib.decompressobj()
        stride = 1 + j['width'] * j['channels'] * j['bits']//8
        expected = stride*j['height']
        seen = 0
        stamp = {}
        data_state = 0
        while True:
            size,kind = struct.unpack('>I4s',take(8))
            check(size <= 128*1024*1024,'单个 PNG 块超过检测范围')
            b = take(size)
            check(struct.unpack('>I',take(4))[0]==zlib.crc32(b,zlib.crc32(kind)), 'PNG 块 CRC 错误')
            if first:
                check(kind==b'IHDR' and size==13, '缺少 IHDR')
                w,hgt,depth,col,compression,fil,interlace = struct.unpack('>IIBBBBB',b)
                check((w,hgt,depth,col,compression,fil,interlace)==(j['width'],j['height'],j['bits'],2 if j['channels']==3 else 6,0,0,0),
                      f'PNG 规格不符，实际 {w}×{hgt} / {depth} bit / 色型 {col} / 隔行 {interlace}')
                first = False
            elif kind==b'IDAT':
                check(data_state!=2,'IDAT 不连续')
                data_state=1
                while b:
                    chunk=infl.decompress(b,min(1048576,expected-seen+1))
                    check(not infl.unused_data and seen+len(chunk)<=expected,'异常 PNG 压缩数据长度')
                    check(all(v<=4 for v in chunk[(-seen)%stride::stride]),'无效扫描线过滤器')
                    seen+=len(chunk)
                    b=infl.unconsumed_tail
            elif kind==b'IEND':
                check(not size and not fp.read(1),'IEND 后有异常数据')
                break
            else:
                if data_state==1:
                    data_state=2
                check(kind!=b'IHDR' and kind!=b'acTL' and
                      (kind==b'PLTE' or (kind[0]&32)), '重复 IHDR、动态 PNG 或未知关键块')
                if kind==b'tEXt' and b'\x00' in b:
                    k,v=b.split(b'\x00',1)
                    if k in (b'Frame',b'Camera',b'Scene',b'cycles.ViewLayer.samples'):
                        stamp[k.decode()]=v.decode('utf-8','replace')[:160]
        check(infl.eof and seen==expected, '像素数据不完整')
        if 'Frame' in stamp:
            check(re.fullmatch(r'[0-9]+',stamp['Frame'].strip()) and int(stamp['Frame'])==f, f'嵌入帧号与文件名不符 {p.name}')
    return dict(sha256=h.hexdigest(),size=p.stat().st_size,metadata=stamp)

def check_scope(folder,j,subset):
    # Fail closed on a second version of a frame, wrong zero padding or out-of-scope numbered PNGs.
    if not folder.is_dir():
        return
    allowed={filename(j,i) for i in subset}
    rx=re.compile(re.escape(j['prefix'])+r'[0-9]+[.]png',re.I)
    extras=sorted(p.name for p in folder.iterdir() if rx.fullmatch(p.name) and p.name not in allowed)
    check(not extras, f'同前缀帧与任务重叠、超范围或位数不符，已停止。共 {len(extras)} 个，前 8 个 {extras[:8]}')

def scan(folder,j,subset):
    check(folder.is_dir(),'目录不存在 '+str(folder))
    rows={};missing=[];bad={};duplicates=[];hashes={}
    for i in subset:
        p=folder/filename(j,i)
        if not p.exists() and not p.is_symlink():
            missing.append(i)
            continue
        try:
            item=probe(p,j,i)
            v=item['sha256']
            check(str(i) not in j.get('kept',{}) or v==j['kept'][str(i)],'原机留存帧哈希已变化')
        except (ValueError,OSError,zlib.error,struct.error) as exc:
            bad[str(i)]=str(exc)
            continue
        if v in hashes:
            duplicates.append([hashes[v],i])
        hashes[v]=i
        rows[str(i)]=item
    return dict(checked=len(rows),rows=rows,missing=missing,invalid=bad,byte_duplicates=duplicates)

def require_complete(a):
    check(not a['invalid'] and not a['missing'], '还有缺帧或无效帧，已停止')

def summary(a):
    print(f"通过 {a['checked']}，缺帧 {len(a['missing'])}，异常 {len(a['invalid'])}，字节重复 {len(a['byte_duplicates'])}",flush=True)
    if a['missing']:
        print('缺帧（前 32 个）',a['missing'][:32])
    if a['invalid']:
        print('异常（前 8 个）',list(a['invalid'].items())[:8])
    if a['byte_duplicates']:
        print('请复核重复帧是否为有意停格',a['byte_duplicates'][:8])

def plan(a):
    check(regular(a.blend) and a.blend.suffix.lower()=='.blend', '请提供真实的 .blend 文件')
    j={k:getattr(a,k) for k in ('start','end','prefix','digits','width','height','channels','bits','fps')}
    j.update(schema='one-take-png-1',blend_sha256=sha(a.blend))
    numbers=specs(j)
    check_scope(a.frames,j,numbers)
    r=scan(a.frames,j,numbers)
    summary(r)
    check(not r['invalid'],'现有异常帧需要保留并单独处理，未写清单')
    j.update(kept={i:v['sha256'] for i,v in r['rows'].items()},todo=r['missing'])
    write_new(a.out,validate(j))
    print('任务清单 SHA-256',sha(a.out))

def audit(a):
    j=load_job(a.job)
    sub={'full':specs(j),'kept':sorted(map(int,j['kept'])),'return':j['todo']}[a.scope]
    check_scope(a.frames,j,sub)
    r=scan(a.frames,j,sub)
    summary(r)
    r.update(scope=a.scope,job_sha256=sha(a.job))
    if a.out:
        write_new(a.out,r)
    require_complete(r)

def render(a):
    j=load_job(a.job)
    check(regular(a.blend) and sha(a.blend)==j['blend_sha256'],'工程指纹与清单不符')
    check(1<=a.batch<=100 and (a.limit is None or a.limit>0),'批量 1–100 帧，limit 为正数')
    check(not a.frames.is_symlink(), '请使用普通目录')
    if a.frames.exists():
        check_scope(a.frames,j,j['todo'])
        r=scan(a.frames,j,j['todo'])
        check(not r['invalid'],'回传区已有异常文件，已保留，请先检查')
        work=r['missing']
    else:
        work=j['todo']
    work=work[:a.limit]
    print('本次预计渲染',len(work),'帧，前 12 个',work[:12],flush=True)
    if not a.execute or not work:
        if not a.execute:
            print('预检结束，未启动 Blender。确认参数、工程来源和磁盘空间后再加 --execute。')
        return
    exe=shutil.which(a.blender)
    check(exe, '找不到 Blender，请用 --blender 指定现有程序')
    a.frames.mkdir(exist_ok=True,parents=True)
    check('#' not in str(a.frames.resolve()),'输出目录不应包含 #')
    for i in range(0,len(work),a.batch):
        batch=work[i:i+a.batch]
        tmp = tempfile.mkdtemp(dir=a.frames, prefix='.batch-')
        try:
            pattern=str(Path(tmp).resolve()/(j['prefix']+'#'*j['digits']))
            cmd=[exe,'--background','--factory-startup','--disable-autoexec',str(a.blend.resolve()),'-F','PNG','-x','1','-o',pattern,
                 '-f',','.join(map(str,batch))]
            if a.device:
                cmd.extend(['--','--cycles-device',a.device])
            # Respect the saved scene, camera and engine. Never execute embedded scripts.
            result=subprocess.run(cmd,check=False)
            for f in batch:
                name=filename(j,f)
                p=Path(tmp)/name
                if p.exists():
                    item=probe(p,j,f)
                    publish(p,a.frames/name)
                    print('已核验',name,item['sha256'],flush=True)
            check(result.returncode==0 and all(regular(a.frames/filename(j,f)) for f in batch),'有帧未完成，已保留已通过的帧')

        except BaseException:
            print('未归档的本批结果保留在',tmp,file=sys.stderr)
            raise
        else:
            # Remove only temporary files from this run that were successfully published.
            for f in batch:
                p=Path(tmp)/filename(j,f)
                if regular(p) and sha(p)==sha(a.frames/p.name):
                    p.unlink()
            if not any(Path(tmp).iterdir()):
                Path(tmp).rmdir()

def merge(a):
    j=load_job(a.job)
    check_scope(a.base,j,map(int,j['kept']))
    check_scope(a.returned,j,j['todo'])
    local=scan(a.base,j,sorted(map(int,j['kept'])))
    remote=scan(a.returned,j,j['todo'])
    for result in (local,remote):
        summary(result)
        require_complete(result)
    report=json.loads(a.report.read_text(encoding='utf-8-sig'))
    check(report.get('scope')=='return' and report.get('job_sha256')==sha(a.job) and
          report.get('rows')==remote['rows'], '回传报告与当前任务或实际文件不符')
    check(not a.dest.exists() and not a.dest.is_symlink(),'请指定全新目标目录，原目录不会被清空')
    check(all(p.resolve() not in a.dest.resolve().parents for p in (a.base,a.returned)), '目标应独立于输入目录')
    if not a.execute:
        print('合并预检通过，未写文件。执行复制时加 --execute。')
        return
    a.dest.mkdir(parents=True,exist_ok=False)
    for i in specs(j):
        name=filename(j,i)
        src=(a.base if str(i) in j['kept'] else a.returned)/name
        expected=(local if str(i) in j['kept'] else remote)['rows'][str(i)]['sha256']
        with src.open('rb') as inp,(a.dest/name).open('xb') as out:
            shutil.copyfileobj(inp,out,2**20)
        check(sha(a.dest/name)==expected, f'复制后哈希不符 {name}')
    result=scan(a.dest,j,specs(j))
    summary(result)
    require_complete(result)
    print('新目录核验完毕，两个来源均保留。')

def parser():
    p=argparse.ArgumentParser(description=__doc__)
    cmds=p.add_subparsers(required=True)
    for mode,fn,paths in [('plan',plan,'frames blend out'),('audit',audit,'job frames'),('render',render,'job frames blend'),('merge',merge,'job base returned report dest')]:
        q=cmds.add_parser(mode)
        q.set_defaults(fn=fn)
        for field in paths.split():
            q.add_argument('--'+field,type=Path,required=True)
        if mode=='plan':
            for label in ('start','end','width','height','bits','channels'):
                q.add_argument('--'+label,type=int,required=True)
            q.add_argument('--fps',required=True)
            q.add_argument('--prefix',required=True)
            q.add_argument('--digits',type=int,default=4)
        if mode=='audit':
            q.add_argument('--scope',choices=['full','kept','return'],default='full')
            q.add_argument('--out',type=Path)
        if mode in ('merge','render'):
            q.add_argument('--execute',action='store_true')
        if mode=='render':
            q.add_argument('--blender',default='blender')
            q.add_argument('--batch',type=int,default=4)
            q.add_argument('--limit',type=int)
            q.add_argument('--device',choices=('CPU','CUDA','OPTIX','HIP','METAL','ONEAPI'))
    return p

if __name__=='__main__':
    try:
        args=parser().parse_args()
        args.fn(args)
    except (KeyError,ValueError,TypeError,ZeroDivisionError,OSError) as exc:
        sys.exit('停止 · '+str(exc))
