import unittest, tempfile, io, zipfile
from pathlib import Path
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from release import capture, package, manifest, digest, handoff
from build import build


class Release(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name).resolve() / "public"
        build(self.out)
        self.key = Ed25519PrivateKey.generate()
        self.blob = package(capture(self.out))
        self.doc = manifest(self.blob, "a" * 40)
        self.received = []
        self.args = dict(
            blob=self.blob,
            document=self.doc,
            signature=self.key.sign(self.doc),
            trusted_key=self.key.public_key().public_bytes_raw(),
            expected_commit="a" * 40,
            approved_digest=digest(self.doc),
            receive=self.received.append,
        )

    def deny(self, **overrides):
        with self.assertRaises((InvalidSignature, ValueError, zipfile.BadZipFile)):
            handoff(**(self.args | overrides))
        self.assertEqual(self.received, [])

    def test_repeat(self):
        other = self.out.parent / "other"
        other.mkdir()
        build(other / "public")
        self.assertEqual(self.blob, package(capture(other / "public")))

    def test_hardlink(self):
        (self.out.parent / "copy").hardlink_to(self.out / "index.html")
        self.assertRaises(ValueError, capture, self.out)

    def test_parent_link(self):
        alias = self.out.parent / "alias"
        alias.symlink_to(self.out.parent)
        self.assertRaises(ValueError, capture, alias / "public")

    def test_path(self):
        self.assertRaises(ValueError, capture, self.out / ".." / "public")

    def test_extra(self):
        for name in [
            ".env",
            "admin.py",
            "main.bundle.js",
            "debug.map",
            "db.sqlite",
            "fixtures.json",
            "HANDOVER.md",
            "wrangler.toml",
        ]:
            with self.subTest(name=name):
                p = self.out / name
                p.touch()
                self.assertRaises(ValueError, capture, self.out)
                p.unlink()

    def test_archive_paths(self):
        for path in [
            "../index.html",
            "/index.html",
            "foo\\index.html",
            "admin/index.html",
        ]:
            with self.subTest(path=path):
                data = io.BytesIO()
                with zipfile.ZipFile(data, "w") as z:
                    z.writestr(path, "bad")
                self.assertRaises(ValueError, manifest, data.getvalue(), "a" * 40)

    def test_signature(self):
        self.deny(signature=b"bad")

    def test_substituted_key(self):
        self.deny(signature=Ed25519PrivateKey.generate().sign(self.doc))

    def test_substituted_manifest(self):
        self.deny(document=self.doc + b" ")

    def test_replay(self):
        self.deny(expected_commit="b" * 40)

    def test_modified(self):
        self.deny(blob=self.blob + b"changed")

    def test_same_commit_other_signed_build(self):
        (self.out / "index.html").write_text("unexpected")
        blob = package(capture(self.out))
        doc = manifest(blob, "a" * 40)
        self.deny(blob=blob, document=doc, signature=self.key.sign(doc))

    def test_after_verification(self):
        def sink(data):
            (self.out / "index.html").write_text("modified")
            self.assertIs(data, self.blob)
            self.assertNotEqual(data, package(capture(self.out)))
            self.received.append(data)

        handoff(**(self.args | dict(receive=sink)))
        self.assertEqual(self.received, [self.blob])

    def test_mutable(self):
        self.deny(blob=bytearray(self.blob))
