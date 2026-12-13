"""Small offline round trip. No Blender, user footage or network required."""
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

KIT=Path(__file__).resolve().parents[1]/'skills/blender-one-take/scripts/framekit.py'

def chunk(label, data):
    return struct.pack('>I',len(data))+label+data+struct.pack('>I',zlib.crc32(label+data))

def frame(index, width=4, depth=8, channels=3):
    head=struct.pack('>IIBBBBB',width,2,depth,{3:2,4:6}[channels],0,0,0)
    row=bytes([0])+bytes([index])*width*channels*(depth//8)
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',head)+chunk(b'tEXt',b'Frame\x00'+f'{index:03d}'.encode())
            +chunk(b'IDAT',zlib.compress(row*2))+chunk(b'IEND',b''))

class ReturnTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        for sub in ['here','there']:
            (self.root/sub).mkdir()
        # File contents are used only to exercise fingerprinting. Never pass this stand-in to Blender.
        (self.root/'dummy.blend').write_bytes(b'fingerprint test only')
        for f in [1,3,5]:
            (self.root/'here'/f'w_{f:04}.png').write_bytes(frame(f))
        for f in [2,4,6]:
            (self.root/'there'/f'w_{f:04}.png').write_bytes(frame(f))
        self.call('plan --blend dummy.blend --frames here --prefix w_ --start 1 --end 6 --width 4 --height 2 --bits 8 --channels 3 --fps 24 --out job.json')
        self.call('audit --job job.json --frames there --scope return --out report.json')
        self.merge='merge --job job.json --base here --returned there --report report.json --dest result'

    def call(self,args,ok=True):
        p=subprocess.run([sys.executable,str(KIT)]+args.split(),cwd=self.root,capture_output=True)
        self.assertEqual(p.returncode==0,ok,p.stderr.decode('utf-8','replace'))
        return p

    def test_noncontiguous_and_dry_run(self):
        j=json.loads((self.root/'job.json').read_text())
        self.assertEqual(j['todo'],[2,4,6])
        self.call(self.merge)
        self.assertFalse((self.root/'result').exists())
        self.call(self.merge+' --execute')
        self.call('audit --job job.json --frames result --out checked.json')
        for f in range(1,7):
            p=self.root/'result'/f'w_{f:04}.png'
            self.assertEqual(p.read_bytes(),frame(f))
            self.assertTrue((self.root/('here' if f%2 else 'there')/p.name).exists())
        self.call(self.merge+' --execute',False)

    def test_extra_kept_in_return(self):
        shutil.copy2(self.root/'here/w_0001.png',self.root/'there')
        self.call(self.merge+' --execute',False)
        self.assertFalse((self.root/'result').exists())

    def test_truncated(self):
        (self.root/'there/w_0002.png').write_bytes(frame(2)[:-2])
        self.call(self.merge,False)

    def test_broken_crc(self):
        b=bytearray(frame(2));b[-15]^=1
        (self.root/'there/w_0002.png').write_bytes(b)
        self.call('audit --job job.json --frames there --scope return',False)

    def test_wrong_stamp_and_specs(self):
        for blob in (frame(3),frame(2,5),frame(2,depth=16),frame(2,channels=4)):
            (self.root/'there/w_0002.png').write_bytes(blob)
            self.call('audit --job job.json --frames there --scope return',False)

    def test_fingerprint_changed(self):
        (self.root/'dummy.blend').write_bytes(b'changed')
        self.call('render --job job.json --blend dummy.blend --frames refresh',False)
        self.assertFalse((self.root/'refresh').exists())

    def test_renamed_and_missing(self):
        (self.root/'there/w_0006.png').rename(self.root/'there/y_0006.png')
        self.call(self.merge,False)

    def test_report_belongs_to_another_job(self):
        p=self.root/'report.json';d=json.loads(p.read_text());d['job_sha256']='0'*64
        p.write_text(json.dumps(d))
        self.call(self.merge,False)

    def test_keep_changed_valid_image(self):
        p=self.root/'here/w_0001.png'
        old=p.read_bytes()
        p.write_bytes(old[:-12]+chunk(b'tEXt',b'Note\x00again')+old[-12:])
        self.call(self.merge,False)

    def test_untrusted_name(self):
        p=self.root/'job.json';j=json.loads(p.read_text());j['prefix']='../'
        p.write_text(json.dumps(j))
        self.call(self.merge,False)

if __name__=='__main__':
    unittest.main()
