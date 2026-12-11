"""Synthetic examples for the three new label-geometry rules."""
import importlib.util
from pathlib import Path
import unittest
import numpy as np

path=Path(__file__).resolve().parents[1]/'ket-qua/checks.py'
spec=importlib.util.spec_from_file_location('submission_checks',path)
checks=importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


def box(**kwargs):
    return dict(dict(id='1',cls='Car',x=15.,y=0.,z=0.,l=4.4,w=1.8,h=1.5,
                     yaw=0.,occluded=False),**kwargs)


def context(*boxes):
    return checks.Context(np.empty((0,4)),list(boxes))


class NewRulesTest(unittest.TestCase):
    def test_swapped_bus_axes_and_no_front_back_claim(self):
        b=box(cls='Bus',l=2.96,w=11.09,h=3.2)
        self.assertEqual(checks.rule_axis_dimensions(b,context(b)),['E1'])
        valid=box(yaw=np.pi)
        self.assertEqual(checks.rule_axis_dimensions(valid,context(valid)),[])
        ped=box(cls='Pedestrian',l=.4,w=.6,h=1.7)
        self.assertEqual(checks.rule_axis_dimensions(ped,context(ped)),[])

    def test_class_candidate_requires_oversize_and_other_class_fit(self):
        b=box(h=2.7)
        self.assertEqual(checks.rule_class_dimensions(b,context(b)),['E4'])
        for valid in (box(),box(l=100,h=20),box(cls='Truck',h=2.7)):
            self.assertEqual(checks.rule_class_dimensions(valid,context(valid)),[])

    def test_occlusion_width_depth_and_existing_attribute(self):
        target,front=box(),box(id='2',x=5,h=2.)
        self.assertEqual(checks.rule_occlusion_geometry(target,context(target,front)),['E8'])
        for other in (box(id='2',x=25),box(id='2',x=5,y=10),box(id='2',x=5,z=10)):
            self.assertEqual(checks.rule_occlusion_geometry(target,context(target,other)),[])
        marked=box(occluded=True)
        self.assertEqual(checks.rule_occlusion_geometry(marked,context(marked,front)),[])

    def test_contract_has_six_rules(self):
        self.assertEqual(len([n for n,v in vars(checks).items() if n.startswith('rule_') and callable(v)]),6)


if __name__=='__main__':
    unittest.main()
