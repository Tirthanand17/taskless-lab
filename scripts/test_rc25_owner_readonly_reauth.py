import unittest,tempfile,json
from pathlib import Path
from scripts.rc25_owner_readonly_reauth import client_config,ROOT,SCOPE
class Tests(unittest.TestCase):
    def test_client_boundary(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"client.json"
            c={"auth_uri":"https://accounts.google.com/o/oauth2/auth","token_uri":"https://oauth2.googleapis.com/token","client_id":"synthetic.apps.googleusercontent.com","client_secret":"synthetic"}
            p.write_text(json.dumps({"installed":c}));self.assertEqual(client_config(p)["installed"],c)
            p.write_text(json.dumps({"web":c}))
            with self.assertRaises(ValueError):client_config(p)
            c["token_uri"]="https://example.com/token";p.write_text(json.dumps({"installed":c}))
            with self.assertRaises(ValueError):client_config(p)
    def test_repo_rejected(self):
        with self.assertRaises(ValueError):client_config(ROOT/"client.json")
        self.assertTrue(SCOPE.endswith("youtube.readonly"))
if __name__=="__main__":unittest.main()
