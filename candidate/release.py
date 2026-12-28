"""G1 offline handoff. Trust inputs come from the caller, never the artifact."""

from pathlib import Path
import hashlib, json, io, os, re, stat, zipfile
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

PAGES = "index about doctrine solutions products careers contact privacy terms cookies disclaimer infrastructure solutions/cloud-hosting solutions/managed-it solutions/software-development solutions/domains-email products/duka products/paamoja products/paamoja/waitlist research research/publications data-protection 404".split()
FILES = frozenset(
    [p + ".html" for p in PAGES]
    + "style.css nav.js core.js busara-labs-mark-light.svg FontNotices.txt PlusJakartaSans-SemiBold.woff2 DMSerifDisplay-Regular.woff2 PlusJakartaSans-Medium.woff2 robots.txt sitemap.xml _headers _redirects".split()
)


def require(ok):
    if not ok:
        raise ValueError("Rejected release")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def capture(path):
    path = Path(path)
    require(
        path.is_absolute()
        and path.resolve(strict=True) == path
        and path.name == "public"
    )
    files = {}

    def walk(directory, prefix):
        expected = {key[len(prefix):].split('/')[0] for key in FILES if key.startswith(prefix)}
        require(set(os.listdir(directory)) == expected)
        for leaf in sorted(expected):
            name = prefix + leaf
            flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            if name not in FILES:
                child = os.open(leaf, flags | os.O_DIRECTORY, dir_fd=directory)
                try:
                    walk(child, name + '/')
                finally:
                    os.close(child)
                continue
            fd = os.open(leaf, flags, dir_fd=directory)
            with os.fdopen(fd, 'rb') as stream:
                info = os.fstat(fd)
                require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= 2000000)
                files[name] = stream.read(2000001)
                require(len(files[name]) == info.st_size)

    directory = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        walk(directory, '')
    finally:
        os.close(directory)
    return files


def package(files):
    require(set(files) == FILES)
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        for name in sorted(FILES):
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, files[name])
    return output.getvalue()


def manifest(blob, revision):
    require(re.fullmatch("[a-f0-9]{40}", revision))
    files = {}
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        require(archive.namelist() == sorted(FILES))
        for info in archive.infolist():
            require(
                info.compress_type == zipfile.ZIP_STORED and info.file_size <= 2000000
            )
            files[info.filename] = archive.read(info)
    require(package(files) == blob)
    return json.dumps(
        dict(
            scope="busara/g2-003/local-only/v1",
            commit=revision,
            archive=digest(blob),
            files={k: digest(v) for k, v in files.items()},
        ),
        sort_keys=True,
        separators=(",", ":"),
    ).encode()


def handoff(
    blob, document, signature, *, trusted_key, expected_commit, approved_digest, receive
):
    # Never reopen a mutable file after verification. The receiver gets these bytes.
    require(all(type(x) is bytes for x in (blob, document, signature)))
    Ed25519PublicKey.from_public_bytes(trusted_key).verify(signature, document)
    require(
        digest(document) == approved_digest
        and document == manifest(blob, expected_commit)
    )
    return receive(blob)
