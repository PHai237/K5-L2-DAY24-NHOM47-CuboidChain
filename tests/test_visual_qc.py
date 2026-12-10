"""Synthetic QC statistics, geometry, HTTP privacy and file-routing regression."""
import json
from contextlib import nullcontext, redirect_stdout
import io
import os
from pathlib import Path
import tempfile
import threading
import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import numpy as np

from prep import visual_qc as qc
from scripts import checks_starter as checks


def fixture(folder):
    seq = folder/'sequence_01'
    (seq/'lidar').mkdir(parents=True)
    points = np.array([[0,0,0,1],[1,0,0,1],[-1,0,0,1],[8,8,-2,1]],dtype='<f4')
    points.tofile(seq/'lidar/100.bin')
    (seq/'cameras/cam01').mkdir(parents=True)
    (seq/'cameras/cam01/100.jpg').write_bytes(b'SYNTHETIC JPEG ROUTING ONLY')
    box = dict(id='101',frame='s01f00',cls='Car',x=0.,y=0.,z=0.,l=4.,w=2.,h=2.,yaw=0.,occluded=False)
    described = qc.describe(box,checks.Context(points,[box]),[])
    report = dict(current=dict(sha256='SYNTHETIC',total_boxes=1,flags=0,unique_flagged_boxes=0,by_code={}),
                  r0=dict(total_boxes=1,flags=0,unique_flagged_boxes=0,by_code={}),
                  cost=dict(chi_phi_sua=0,kept=1,edited=0,deleted=0,added=0),metadata=dict(task=1,job=1),
                  frames={'s01f00':dict(index=0,cameras=['cam01'],total_points=4,
                                         versions=dict(current=[described],r0=[described]))})
    return points,report


class StatisticsTest(unittest.TestCase):
    def test_duplicate_codes_count_once_per_box_and_preserve_denominator(self):
        rows=[dict(frame='s01f00',id='1',**{'class':'Car'},x='0',y='0'),
              dict(frame='s01f00',id='2',**{'class':'Truck'},x='51',y='0')]
        flags=[dict(frame='s01f00',box_id='1',ma_loi='E2'),dict(frame='s01f00',box_id='1',ma_loi='E3')]
        result=qc.summarize(rows,flags)
        self.assertEqual((result['total_boxes'],result['within_50m'],result['flags'],result['unique_flagged_boxes']),(2,1,2,1))
        self.assertEqual(result['by_class'],{'Car':2})
        with self.assertRaises(ValueError):
            qc.summarize(rows,[dict(frame='s01f00',box_id='missing',ma_loi='E2')])

    def test_oriented_point_count_and_sparse_warning(self):
        box=dict(id='1',frame='s01f00',cls='Car',x=0.,y=0.,z=0.,l=4.,w=1.,h=2.,yaw=np.pi/2,occluded=True)
        points=np.array([[0,1.5,0,1],[1.5,0,0,1]],dtype='<f4')
        result=qc.describe(box,checks.Context(points,[box]),[dict(ma_loi='E6',luat='R_PTS')])
        self.assertEqual(result['point_count'],1)
        self.assertIn('not proof',result['flags'][0]['detail'])
        self.assertIsNone(result['ground'])

    def test_prepare_uses_official_tools_keeps_empty_frames_and_rejects_stale_hash(self):
        folder_root=qc.ROOT/'local'
        folder_root.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='SYNTHETIC-qc-prepare-',dir=folder_root) as directory:
            root=Path(directory)
            data=root/'data'
            data.mkdir()
            points,_=fixture(data)
            for n in range(1,6):
                points.tofile(data/f'sequence_01/lidar/{100+n}.bin')
                (data/f'sequence_01/cameras/cam01/{100+n}.jpg').write_bytes(b'SYNTHETIC')
            snapshot=root/'current.csv'
            snapshot.write_text('frame,id,class,x,y,z,l,w,h,yaw,occluded\ns01f00,101,Car,0,0,0,4,2,2,0,0\n',encoding='utf-8')
            r0=root/'r0.csv'
            r0.write_bytes(snapshot.read_bytes())
            receipt=root/'receipt.json'
            meta=dict(snapshot_sha256=qc.digest(snapshot),r0_sha256=qc.digest(r0),
                      shape_count=1,frames=[f's01f{n:02d}' for n in range(6)],task=1,job=1)
            qc.write_json(receipt,meta)
            with redirect_stdout(io.StringIO()):
                result=qc.prepare(snapshot,r0,receipt,data,root/'analysis')
            self.assertEqual(result['cost']['kept'],1)
            self.assertEqual(len(result['frames']),6)
            self.assertEqual(result['frames']['s01f05']['versions']['current'],[])
            self.assertEqual(qc.digest(r0),meta['r0_sha256'])
            with self.assertRaises(ValueError):qc.prepare(snapshot,r0,receipt,data,root/'analysis')
            snapshot.write_text(snapshot.read_text()+'s01f00,102,Car,9,0,0,4,2,2,0,0\n',encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'hash'):qc.prepare(snapshot,r0,receipt,data,root/'stale')


class CaptureTest(unittest.TestCase):
    def test_capture_read_only_calls_official_export_and_preserves_source_and_credentials(self):
        from scripts import day24_helper as h
        with tempfile.TemporaryDirectory(prefix='day24-SYNTHETIC-capture-') as directory:
            root=Path(directory)
            out=root/'local/qc/new'
            (root/'ket-qua/snapshots').mkdir(parents=True)
            r0=root/'ket-qua/snapshots/r0_L1.csv'
            r0.write_bytes(b'SYNTHETIC protected original')
            labels=[NS(id=i,name=name,type='cuboid') for i,name in enumerate(sorted(h.CLASSES),1)]
            car_id=next(label.id for label in labels if label.name=='Car')
            shape=NS(id=101,label_id=car_id,frame=0,type=NS(value='cuboid'),
                     points=[0.,0.,0.,0.,0.,0.,4.,2.,2.]+[0.]*7,occluded=False)
            frames=[f's01f{i:02d}' for i in range(6)]
            task=NS(name='SYNTHETIC',dimension='3d',size=6,
                    get_meta=lambda:NS(frames=[NS(name=f+'.pcd') for f in frames]),
                    get_labels=lambda:labels,get_annotations=lambda:NS(shapes=[shape],tags=[],tracks=[]),
                    get_jobs=lambda:[NS(id=1)])
            def exporter(command,**kwargs):
                self.assertTrue(command[3].endswith('export_snapshot.py'))
                target=Path(command[command.index('--out')+1])
                target.write_text('frame,id,class,x,y,z,l,w,h,yaw,occluded\ns01f00,101,Car,0,0,0,4,2,2,0,0\n',encoding='utf-8')
            with patch.object(qc,'ROOT',root),patch.object(h,'OUT',root/'ket-qua'),\
                 patch.object(h,'part',return_value={'T':'HAI','frames':' '.join(frames)}),\
                 patch.object(h,'registry',return_value=(None,{'task':1})),\
                 patch.object(h,'login',return_value=nullcontext(NS(tasks=NS(retrieve=lambda ident:task)))),\
                 patch.dict(os.environ,{'CVAT_PASSWORD':'SYNTHETIC_ONLY'}),\
                 patch.object(qc.subprocess,'run',side_effect=exporter):
                result=qc.capture('L1','synthetic','http://localhost:8080',out)
                self.assertEqual(os.environ['CVAT_PASSWORD'],'SYNTHETIC_ONLY')
            self.assertEqual(result['shape_count'],1)
            self.assertEqual(result['frame_count'],6)
            self.assertEqual(r0.read_bytes(),b'SYNTHETIC protected original')
            self.assertEqual(shape.points[3:5],[0.,0.])
            self.assertTrue(result['read_only'])


class HTTPTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='day24-SYNTHETIC-qc-')
        self.data=Path(self.temp.name)
        self.points,self.report=fixture(self.data)
        self.server=qc.make_server(self.report,self.data,0)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
        self.base,self.token=self.server.viewer_url.split('/#')

    def tearDown(self):
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()
        self.temp.cleanup()

    def get(self,path,token=True,**headers):
        if token:headers['X-QC-Token']=self.token
        return urlopen(Request(self.base+path,headers=headers),timeout=3)

    def test_read_only_token_origin_and_traversal_guards(self):
        for path,headers in [('/api/report',{}),('/api/report',{'Origin':'https://outside.invalid'}),('/api/frame/s01f01/points',{}),('/api/frame/../../.env/points',{})]:
            with self.subTest(path=path,headers=headers),self.assertRaises(HTTPError) as error:
                self.get(path,token=bool(headers) or path!='/api/report',**headers)
            self.assertIn(error.exception.code,[403,404])
        with self.assertRaises(HTTPError) as error:
            urlopen(Request(self.base+'/api/report',method='POST'),timeout=3)
        self.assertEqual(error.exception.code,501)

    def test_frame_points_camera_and_assets_are_whitelisted(self):
        with self.get('/api/frame/s01f00/points') as response:
            self.assertEqual(response.read(),self.points.tobytes())
            self.assertEqual(response.headers['Cache-Control'],'no-store')
        with self.get('/api/frame/s01f00/cam01?token='+self.token,token=False) as response:
            self.assertEqual(response.read(),b'SYNTHETIC JPEG ROUTING ONLY')
        with self.get('/api/report') as response:
            self.assertEqual(json.load(response)['current']['sha256'],'SYNTHETIC')
        with self.get('/',token=False) as response:
            self.assertIn(b'id="overview"',response.read())
        with self.get('/qc.js',token=False) as response:
            self.assertIn(b'X-QC-Token',response.read())
        for frame in ['../s01f00','s01f01','s1f0']:
            with self.assertRaises(ValueError):qc.resolve_frame(self.data,frame)


if __name__=='__main__':unittest.main()
