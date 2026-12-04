import os, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
class LicenseHubTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        os.environ['LICENSEHUB_DATA_DIR'] = cls.tmp.name
        os.environ['LICENSEHUB_SECRET'] = 'isolated-ci-only'
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'backend'))
        import app as module
        cls.module = module
        root = Path(__file__).resolve().parents[1]
        for folder in (root/'frontend'/'templates', root/'templates'):
            if folder.is_dir(): module.app.template_folder = str(folder); break
        module.app.config['TESTING'] = True
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def test_health(self):
        with self.module.app.test_client() as c:
            self.assertEqual(c.get('/health').status_code, 200)
    def test_home(self):
        with self.module.app.test_client() as c: self.assertEqual(c.get('/').status_code,200)
    def test_catalog(self):
        with self.module.app.test_client() as c: self.assertEqual(c.get('/catalog').status_code,200)
    def test_dashboard_requires_login(self):
        with self.module.app.test_client() as c: self.assertEqual(c.get('/dashboard').status_code,302)
    def test_admin_requires_login(self):
        with self.module.app.test_client() as c: self.assertIn(c.get('/admin').status_code,(302,401,403))
    def test_private_hosts(self):
        for host in ('localhost','127.0.0.1','::1','224.0.0.1'):
            with self.subTest(host=host), self.assertRaises(ValueError): self.module.safe_host(host)
    def test_products(self): self.assertEqual(set(self.module.PRODUCTS), {'SSL/TLS','Code Signing','Document Signing','Private CA'})
    def test_plan_policy(self): self.assertEqual(self.module.MIN_PLAN['Private CA'],'Enterprise')
    def test_sqlite_foreign_keys(self):
        with self.module.db() as db: self.assertEqual(db.execute('PRAGMA foreign_keys').fetchone()[0],1)
    def test_cookie_security(self): self.assertTrue(self.module.app.config['SESSION_COOKIE_HTTPONLY'])
