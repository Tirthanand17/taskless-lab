import unittest,tempfile,zipfile,hashlib
from pathlib import Path
from unittest.mock import patch
from bundle_review_rc24 import create,verify_bundle
class Tests(unittest.TestCase):
    def test_exact_and_tampered(self):
        with tempfile.TemporaryDirectory() as t:
            q=Path(t);folder=q/"source";folder.mkdir()
            (folder/"HANDOFF_QA.json").write_bytes(b"review")
            expected={"HANDOFF_QA.json":hashlib.sha256(b"review").hexdigest()}
            with patch("bundle_review_rc24.manifest",return_value=expected):
                p=q/"review.zip";self.assertEqual(create("day",folder,p)["files_verified"],1)
                with self.assertRaises(ValueError):create("day",folder,p)
                b=q/"bad.zip"
                with zipfile.ZipFile(b,"w") as z:z.writestr("HANDOFF_QA.json",b"tampered")
                with self.assertRaises(ValueError):verify_bundle("day",b)
                with zipfile.ZipFile(b,"w") as z:z.writestr("../escape",b"review")
                with self.assertRaises(ValueError):verify_bundle("day",b)
    def test_extra_member(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"x.zip"
            with zipfile.ZipFile(p,"w") as z:z.writestr("HANDOFF_QA.json",b"review");z.writestr("secret.json",b"not allowed")
            with patch("bundle_review_rc24.manifest",return_value={"HANDOFF_QA.json":hashlib.sha256(b"review").hexdigest()}):
                with self.assertRaises(ValueError):verify_bundle("day",p)
if __name__=="__main__":unittest.main()
