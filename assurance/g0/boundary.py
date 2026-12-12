"""Compare a flat public directory to an independently reviewed SHA256 manifest."""
from pathlib import Path
from hashlib import sha256
import tempfile, unittest, json, sys

names = set("index about doctrine solutions products careers contact privacy terms cookies disclaimer research-journal 404".split())
allowed = {p+".html" for p in names} | set("style.css terrain.svg busara-labs-mark-light.svg DMSerifDisplay-Regular.woff2 PlusJakartaSans-Medium.woff2 robots.txt sitemap.xml _headers _redirects".split())

def inspect(out, manifest):
    files = list(out.iterdir())
    if out.is_symlink() or {p.name for p in files} != allowed or set(manifest)!=allowed:
        raise ValueError("Unexpected public tree")
    for p in files:
        if p.is_symlink() or not p.is_file() or p.stat().st_nlink!=1:
            raise ValueError("Unsafe entry")
        if sha256(p.read_bytes()).hexdigest()!=manifest[p.name]:
            raise ValueError("Unreviewed bytes")

class Boundary(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out=Path(tmp.name)
        for name in allowed:
            (self.out/name).write_bytes(b'fixture')
        self.digest={n:sha256(b'fixture').hexdigest() for n in allowed}
    def test_exact(self):
        inspect(self.out,self.digest)
    def test_changed(self):
        (self.out/'style.css').write_text('internal fixture')
        self.assertRaises(ValueError,inspect,self.out,self.digest)
    def test_missing(self):
        (self.out/'404.html').unlink()
        self.assertRaises(ValueError,inspect,self.out,self.digest)
    def test_symlink(self):
        p=self.out/'index.html'
        p.unlink()
        p.symlink_to('404.html')
        self.assertRaises(ValueError,inspect,self.out,self.digest)
    def test_nested(self):
        (self.out/'api').mkdir()
        self.assertRaises(ValueError,inspect,self.out,self.digest)

def reject(name):
    def test(self):
        (self.out/name).touch()
        self.assertRaises(ValueError,inspect,self.out,self.digest)
    return test
for item in 'src.ts .git .env wrangler.toml HANDOVER.md fixture.json backup.sql admin.py config.js main.js.map'.split():
    setattr(Boundary,'test_extra_'+item.replace('.','_'),reject(item))
if __name__=='__main__':
    if len(sys.argv)==3:
        inspect(Path(sys.argv[1]),json.loads(Path(sys.argv[2]).read_text()))
    else:
        unittest.main(verbosity=2)
