import unittest,tempfile,os,hashlib
from pathlib import Path
from unittest.mock import patch
from cryptography.exceptions import InvalidTag
from scripts.rc25_sealed_review import seal,verify,key
class Tests(unittest.TestCase):
    def test_encryption_and_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            q=Path(t);bundle=q/"b.zip";bundle.write_bytes(b"synthetic private data")
            r={"bundle_sha256":hashlib.sha256(bundle.read_bytes()).hexdigest()}
            with patch("scripts.rc25_sealed_review.verify_bundle",return_value=r):
                out=q/"review.sealed";k=os.urandom(32)
                seal("2026-12-04",bundle,out,k)
                self.assertNotIn(bundle.read_bytes(),out.read_bytes())
                self.assertTrue(verify("2026-12-04",out,k)["encrypted_transport_verified"])
                with self.assertRaises(InvalidTag):verify("2026-12-05",out,k)
                with self.assertRaises(InvalidTag):verify("2026-12-04",out,os.urandom(32))
                b=out.read_bytes();out.write_bytes(b[:-1]+bytes([b[-1]^1]))
                with self.assertRaises(InvalidTag):verify("2026-12-04",out,k)
    def test_missing_key(self):
        with patch.dict(os.environ,{"FLOWMINUTE_REVIEW_TRANSPORT_KEY_HEX":""}):
            with self.assertRaises(ValueError):key()
if __name__=="__main__":unittest.main()
