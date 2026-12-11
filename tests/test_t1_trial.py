"""Synthetic-only confirmation and separation guards for the T1 trial."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from prep import t1_trial as trial
from prep import guideline_print


class TrialSafetyTest(unittest.TestCase):
    def test_exactly_two_outside_the_entire_main_allocation(self):
        main=['s01f00','s02f01','s03f02','s04f03']
        trial.validate_frames(['s05f40','s01f47'],main)
        for frames in [['s01f00','s05f40'],['s05f40','s05f40'],['s05f40'],['s5f40','s01f47']]:
            with self.subTest(frames=frames),self.assertRaises(ValueError):
                trial.validate_frames(frames,main)

    def test_no_login_or_inference_before_matching_confirmation(self):
        with tempfile.TemporaryDirectory(prefix='SYNTHETIC-t1-') as directory:
            root=Path(directory)
            folder=root/'local/trial'
            folder.mkdir(parents=True)
            (folder/'plan.json').write_text(json.dumps(dict(frames=['s05f40','s01f47'])),encoding='utf-8')
            with patch.object(trial,'ROOT',root),patch.object(trial.h,'login') as login:
                with self.assertRaisesRegex(ValueError,'confirmation'):
                    trial.run(folder,['s01f47','s05f40'],'synthetic','http://localhost:8080')
                login.assert_not_called()

    def test_output_cannot_escape_private_local_folder(self):
        with tempfile.TemporaryDirectory(prefix='SYNTHETIC-t1-') as directory:
            root=Path(directory)
            with patch.object(trial,'ROOT',root),patch.object(trial.h,'validated_data') as data_check:
                with self.assertRaises(ValueError):trial.plan(root/'data',['s05f40','s01f47'],root/'ket-qua')
                data_check.assert_not_called()


class PrintSafetyTest(unittest.TestCase):
    def test_print_escapes_content_and_preserves_an_existing_draft(self):
        with tempfile.TemporaryDirectory(prefix='SYNTHETIC-guideline-') as directory:
            root=Path(directory)
            source=root/'draft.md'
            source.write_text('# BẢN NHÁP\n\n<script>unsafe</script>\n\n| Rule | Căn | Lỗi |\n| --- | --- | --- |\n| R-01 | **Đáy** | `E2` |\n',encoding='utf-8')
            target=root/'local/print.html'
            with patch.object(guideline_print,'ROOT',root):
                guideline_print.render(source,target)
                result=target.read_text(encoding='utf-8')
                self.assertNotIn('<script>',result)
                self.assertIn('&lt;script&gt;',result)
                self.assertIn('<strong>Đáy</strong>',result)
                self.assertIn('size:A4 portrait',result)
                with self.assertRaises(FileExistsError):guideline_print.render(source,target)
                self.assertEqual(target.read_text(encoding='utf-8'),result)

    def test_draft_print_cannot_be_written_to_submission(self):
        with tempfile.TemporaryDirectory(prefix='SYNTHETIC-guideline-') as directory:
            root=Path(directory)
            with patch.object(guideline_print,'ROOT',root):
                with self.assertRaises(ValueError):guideline_print.render(root/'draft.md',root/'ket-qua/print.html')


if __name__=='__main__':unittest.main()
