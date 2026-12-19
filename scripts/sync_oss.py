"""Mirror the two signed binaries without executing or extracting release code."""

import hashlib
import json
import os
import re
import sys
import time
import zipfile
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

KEY = Ed25519PublicKey.from_public_bytes(
    bytes.fromhex("d66d175e0a2bcbea1eaa1f6eab2e8c11ebc7ca4d456734fa11661fee4ca0cfc1")
)
PREFIX = "ocr/"


def index(root, tag):
    result = {"tag": tag, "protocol": 2, "packages": {}}
    for target in ("macos-arm64", "windows-x64"):
        name = f"SoilQuake-PaddleOCR-{target}.sqocr"
        path = root / name
        if path.stat().st_size > 1024**3:
            raise ValueError(name)
        with path.open("rb") as f:
            signature = f.read(64)
            digest = hashlib.file_digest(f, "sha256").digest()
        KEY.verify(signature, b"SoilQuake/PaddleOCR/v1\0" + digest)
        with path.open("rb") as f:
            sha = hashlib.file_digest(f, "sha256").hexdigest()
        if (root / (name + ".sha256")).read_text().split() != [sha, name]:
            raise ValueError(f"Invalid checksum for {name}")
        with zipfile.ZipFile(path) as z:
            if z.getinfo("manifest.json").file_size > 8192:
                raise ValueError("Invalid manifest")
            info = json.loads(z.read("manifest.json"))
        if (
            info["platform"] != target
            or info["protocol"] != 2
            or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", info["version"])
        ):
            raise ValueError(name)
        result["packages"][target] = {"version": info["version"], "sha256": sha}
    return result


def publish(root, release, bucket):
    import oss2

    key = PREFIX + "latest.json"
    try:
        previous = json.loads(bucket.get_object(key).read())
    except oss2.exceptions.NoSuchKey:
        previous = None

    def matches(dest, md5):
        try:
            return bucket.head_object(dest).etag.lower() == md5.hex()
        except oss2.exceptions.ServerError as exc:
            if exc.status == 404:
                return False
            raise

    def put(path):
        dest = PREFIX + path.name
        with path.open("rb") as f:
            md5 = hashlib.file_digest(f, "md5").digest()
            headers = {
                "Content-MD5": oss2.utils.b64encode_as_string(md5),
                "Cache-Control": "no-cache",
                "x-oss-storage-class": "Standard",
            }
            for attempt in range(3):
                try:
                    # Resume a partial release, including a lost PUT response.
                    if matches(dest, md5):
                        print("Unchanged", path.name, flush=True)
                        return
                    f.seek(0)
                    bucket.put_object(dest, f, headers=headers)
                    if not matches(dest, md5):
                        raise ValueError(f"Remote mismatch: {path.name}")
                    print("Verified", path.name, flush=True)
                    return
                except (
                    oss2.exceptions.RequestError,
                    oss2.exceptions.ServerError,
                ) as exc:
                    if attempt == 2 or (
                        0 < exc.status < 500 and exc.status not in (408, 429)
                    ):
                        raise
                    time.sleep(5 * (attempt + 1))

    for target, item in release["packages"].items():
        if previous:
            old = previous["packages"][target]
            if tuple(map(int, item["version"].split("."))) < tuple(
                map(int, old["version"].split("."))
            ):
                raise ValueError("Refusing a downgrade")
            if old["version"] == item["version"] and old["sha256"] != item["sha256"]:
                raise ValueError("Changed binary must have a new version")
    for target in release["packages"]:
        name = f"SoilQuake-PaddleOCR-{target}.sqocr"
        put(root / name)
        put(root / (name + ".sha256"))
    manifest = root / "latest.json"
    manifest.write_text(json.dumps(release, indent=2) + "\n")
    put(manifest)


if __name__ == "__main__":
    import oss2

    root = Path(sys.argv[1])
    release = index(root, os.environ["OCR_TAG"])
    auth = oss2.StsAuth(
        os.environ["OSS_ID"],
        os.environ["OSS_SECRET"],
        os.environ["OSS_TOKEN"],
        auth_version="v4",
    )
    bucket = oss2.Bucket(
        auth,
        "https://oss-cn-hangzhou.aliyuncs.com",
        "soilquake-ocr",
        region="cn-hangzhou",
        connect_timeout=120,
    )
    publish(root, release, bucket)
