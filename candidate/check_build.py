"""Build twice, then optionally export local demonstration evidence."""

from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from build import build
from release import capture, package, manifest, handoff, digest, require


def once(variant="B1"):
    with TemporaryDirectory() as folder:
        out = Path(folder).resolve() / "public"
        build(out, variant)
        return package(capture(out))


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True
    ).strip()
    require(
        not subprocess.check_output(
            ["git", "status", "--porcelain", "--untracked-files=normal"], cwd=root
        )
    )
    variant = sys.argv[2] if len(sys.argv) > 2 else "B1"
    blob = once(variant)
    require(once(variant) == blob)
    document = manifest(blob, revision)
    key = Ed25519PrivateKey.generate()
    public = key.public_key().public_bytes_raw()
    signature = key.sign(document)
    received = handoff(
        blob,
        document,
        signature,
        trusted_key=public,
        expected_commit=revision,
        approved_digest=digest(document),
        receive=lambda b: b,
    )
    require(received is blob)
    print(
        "Commit",
        revision,
        "\nArtifact",
        digest(received),
        "\nManifest",
        digest(document),
        "\nEphemeral public key",
        public.hex(),
    )
    if len(sys.argv) > 1:
        dest = Path(sys.argv[1])
        dest.mkdir(exist_ok=False)
        for name, content in [
            ("artifact.zip", received),
            ("manifest.json", document),
            ("manifest.sig", signature),
            ("demo.pub", public),
        ]:
            (dest / name).write_bytes(content)
