"""Synthetic sampling tests: quotas, reproducibility, and no invented observations."""
import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from prep.qc5_sample import ROOT, freeze_commit, load_boxes, prepare, select_sample


def population():
    return [dict(lat=f'L{p}', frame=f's0{p}f{n % 6:02}', id=str(n),
                 **{'class': 'Bus' if n == 19 else 'Car'},
                 dist_m=40. if n == 19 else 10., x='10', y='0', z='0',
                 l='4', w='2', h='2', yaw='0', occluded='0')
            for p in range(1, 5) for n in range(20)]


class SamplingTest(unittest.TestCase):
    def test_reproducible_unique_quotas_independent_of_input_order(self):
        boxes = population()
        hard = {b['frame'] for b in boxes if b['frame'].endswith('00')}
        sample = select_sample(boxes, ['L1', 'L2', 'L3', 'L4'], hard, 'SYNTHETIC')
        self.assertEqual(sample, select_sample(boxes[::-1], ['L4', 'L3', 'L2', 'L1'], hard, 'SYNTHETIC'))
        self.assertEqual(len(sample), 60)
        self.assertEqual(len({(b['lat'], b['frame'], b['id']) for b in sample}), 60)
        self.assertTrue(all(sum(b['lat'] == f'L{p}' for b in sample) >= 10 for p in range(1, 5)))
        self.assertGreaterEqual(sum(b['frame'] in hard for b in sample), 6)
        self.assertTrue(any(b['class'] == 'Bus' for b in sample))
        self.assertTrue(any(b['dist_m'] > 30 for b in sample))

    def test_missing_hard_frames_or_insufficient_population_stops(self):
        with self.assertRaisesRegex(ValueError, 'frame khó'):
            select_sample(population(), ['L1', 'L2', 'L3', 'L4'], set(), 'SYNTHETIC')
        with self.assertRaisesRegex(ValueError, 'quota'):
            select_sample(population()[:9], ['L1'], {'s01f00'}, 'SYNTHETIC')

    def test_duplicate_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Trùng'):
            select_sample(population() + population()[:1], ['L1'], {'s01f00'}, 'SYNTHETIC')

    def test_missing_r2_is_not_replaced_with_r1(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, 'r2_L1_K2'):
                load_boxes(Path(tmp), {'L1': {'frames': 's01f00'}})

    def test_changed_file_is_rejected_against_frozen_commit(self):
        with patch('prep.qc5_sample.subprocess.check_output',
                   side_effect=[b'commit\n', b'old-blob\n', b'new-blob\n']):
            with self.assertRaisesRegex(ValueError, 'khác commit'):
                freeze_commit([ROOT / 'ket-qua/guideline_v1.md'], 'HEAD')

    def test_blank_results_and_sweep_include_empty_frames_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'snapshots').mkdir()
            schedule = root / 'schedule_r2.csv'
            with schedule.open('w', newline='', encoding='utf-8') as stream:
                writer = csv.writer(stream)
                writer.writerow(['lat', 'frames', 'T', 'K1', 'K2'])
                for p in range(1, 5):
                    writer.writerow([f'L{p}', ' '.join(f's0{p}f{n:02}' for n in range(6)), 'A', 'B', 'C'])
            (root / 'guideline_v1.md').write_text('SYNTHETIC', encoding='utf-8')
            fields = ['frame', 'id', 'class', 'x', 'y', 'z', 'l', 'w', 'h', 'yaw', 'occluded']
            for p in range(1, 5):
                with (root / 'snapshots' / f'r2_L{p}_K2.csv').open('w', newline='', encoding='utf-8') as stream:
                    writer = csv.DictWriter(stream, fieldnames=fields)
                    writer.writeheader()
                    # Deliberately leave frame 5 empty.
                    writer.writerows({k: b[k] for k in fields} for b in population()
                                     if b['lat'] == f'L{p}' and b['frame'] != f's0{p}f05')
            target = root / 'sample'
            with patch('prep.qc5_sample.freeze_commit', return_value='synthetic-only'):
                result = prepare(root, target, {'s01f00', 's02f00', 's03f00', 's04f00'}, 'SYNTHETIC', 'HEAD', 'Synthetic fixture')
                self.assertEqual(result['status'], 'UNREVIEWED')
                with (target / 'qc5.csv').open(encoding='utf-8-sig', newline='') as stream:
                    rows = list(csv.DictReader(stream))
                expected = (ROOT / 'docs/qc5.csv').read_text(encoding='utf-8').strip().split(',')
                self.assertEqual(list(rows[0]), expected)
                for row in rows:
                    for field in ('dung_sai', 'ma_loi', 'muc', 'rule_id', 'ambiguous_pending', 'ghi_chu'):
                        self.assertEqual(row[field], '')
                self.assertEqual([r['frame'] for r in result['sweep']], [f's0{p}f05' for p in range(1, 5)])
                original = (target / 'qc5.csv').read_bytes()
                with self.assertRaises(FileExistsError):
                    prepare(root, target, {'s01f00', 's02f00', 's03f00', 's04f00'}, 'SYNTHETIC', 'HEAD', 'Synthetic fixture')
                self.assertEqual((target / 'qc5.csv').read_bytes(), original)


if __name__ == '__main__':
    unittest.main()
