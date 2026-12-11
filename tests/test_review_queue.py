"""Synthetic queue rendering; never creates human audit."""
import unittest
from prep.review_queue import build, render


class QueueTest(unittest.TestCase):
    def test_two_flags_one_box_and_safe_render(self):
        box=dict(id='101',cls='Car',bottom=-1.0,ground=-1.5,point_count=8,
                 flags=[dict(rule='R_DAY',code='E2',detail='synthetic'),
                        dict(rule='R_SIZE',code='E3',detail='SYNTHETIC </script><img>')])
        report=dict(current=dict(sha256='SYNTHETIC'),metadata=dict(task=1,job=2),
                    frames={'s01f00':dict(index=0,versions=dict(current=[box]))})
        cards=build(report)
        self.assertEqual(len(cards),2)
        self.assertIn('cao',cards[0]['reason'])
        self.assertIn('0.500',cards[0]['reason'])
        self.assertEqual(cards[0]['snapshot_sha256'],'SYNTHETIC')
        page=render(cards,'SYNTHETIC')
        self.assertNotIn('</script><img>',page)
        self.assertIn('không phải số Objects',page)
        self.assertNotIn('confirmed: true',page)


if __name__ == '__main__':
    unittest.main()
