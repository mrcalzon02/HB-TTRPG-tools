"""Offline HTTP-resume and staged acquisition fixtures. No external network."""
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import station_acquisition as sa

URL = "https://github.com/owner/repo/releases/download/v1/Server.zip"
PAYLOAD = b"station-release-fixture-data"
SIZE = len(PAYLOAD)
DIGEST = hashlib.sha256(PAYLOAD).hexdigest()
ETAG = '"immutable-fixture-1"'


class Response(io.BytesIO):
    def __init__(self, body, status=200, headers=None, break_after=None, failure=OSError):
        super().__init__(body)
        self.status = status
        self.headers = headers or {}
        self.break_after = break_after
        self.failure = failure

    def geturl(self):
        return URL

    def read(self, n=-1):
        if self.break_after is not None:
            remaining = self.break_after - self.tell()
            if remaining <= 0:
                raise self.failure("fixture interruption")
            n = remaining if n < 0 else min(n, remaining)
        return super().read(n)


class ResumeFixtures(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.cache = sa._cache_directory(self.base)
        self.key, self.identity = sa._cache_identity(URL, DIGEST, SIZE)
        self.part = self.cache / (self.key + ".part")
        self.meta = self.cache / (self.key + ".json")
        self.destination = self.base / "verified.zip"

    def first_partial(self, prefix, failure=OSError):
        response = Response(PAYLOAD, headers={"Content-Length": str(SIZE), "ETag": ETAG},
                            break_after=prefix, failure=failure)
        with patch.object(sa, "_open", return_value=response):
            with self.assertRaises(failure):
                sa._download_resumable(URL, self.destination, SIZE, DIGEST, None, self.cache)
        self.assertFalse(self.destination.exists())
        self.assertEqual(self.part.read_bytes(), PAYLOAD[:prefix])
        self.assertEqual(sa._read_meta(self.meta, self.identity), ETAG)

    def resume_response(self, prefix, body=None, etag=ETAG, content_range=None):
        return Response(PAYLOAD[prefix:] if body is None else body, status=206,
            headers={
                "Content-Length": str(SIZE-prefix),
                "ETag": etag,
                "Content-Range": content_range or "bytes {}-{}/{}".format(prefix, SIZE-1, SIZE),
            })

    def test_interruption_preserves_prefix_and_exact_range_resumes(self):
        prefix = 9
        self.first_partial(prefix)
        with patch.object(sa, "_open", return_value=self.resume_response(prefix)) as opener:
            result = sa._download_resumable(URL, self.destination, SIZE, DIGEST, None, self.cache)
        self.assertEqual(result, (SIZE, DIGEST))
        self.assertEqual(self.destination.read_bytes(), PAYLOAD)
        self.assertEqual(opener.call_args.args[2], {"Range": "bytes=9-", "If-Range": ETAG})
        self.assertEqual(self.part.read_bytes(), PAYLOAD)

    def test_keyboard_cancellation_releases_lock_and_resumes(self):
        prefix = 6
        self.first_partial(prefix, KeyboardInterrupt)
        with patch.object(sa, "_open", return_value=self.resume_response(prefix)):
            sa._download_resumable(URL, self.destination, SIZE, DIGEST, None, self.cache)
        self.assertEqual(self.destination.read_bytes(), PAYLOAD)

    def test_invalid_206_never_appends_and_failed_restart_keeps_prefix(self):
        self.first_partial(7)
        bad = self.resume_response(7, etag='"changed"', content_range="bytes 0-27/28")
        with patch.object(sa, "_open", side_effect=[bad, OSError("network unavailable")]) as opener:
            with self.assertRaises(OSError):
                sa._download_resumable(URL, self.destination, SIZE, DIGEST, None, self.cache)
        self.assertEqual(self.part.read_bytes(), PAYLOAD[:7])
        self.assertEqual(sa._read_meta(self.meta, self.identity), ETAG)
        self.assertFalse(self.destination.exists())
        self.assertEqual(opener.call_args_list[1].args, (URL, "application/octet-stream"))

    def test_ignored_range_full_restart_replaces_not_appends(self):
        self.first_partial(5)
        old = Response(PAYLOAD, status=200, headers={"Content-Length": str(SIZE), "ETag": '"new"'})
        fresh = Response(PAYLOAD, status=200, headers={"Content-Length": str(SIZE), "ETag": '"new"'})
        with patch.object(sa, "_open", side_effect=[old, fresh]):
            result = sa._download_resumable(URL, self.destination, SIZE, DIGEST, None, self.cache)
        self.assertEqual(result, (SIZE, DIGEST))
        self.assertEqual(self.part.read_bytes(), PAYLOAD)
        self.assertEqual(sa._read_meta(self.meta, self.identity), '"new"')

    def test_complete_sha_mismatch_discards_poisoned_cache(self):
        prefix = 8
        self.first_partial(prefix)
        bad = self.resume_response(prefix, body=b"x" * (SIZE-prefix))
        with patch.object(sa, "_open", return_value=bad):
            with self.assertRaises(sa.AcquisitionError):
                sa._download_resumable(URL, self.destination, SIZE, DIGEST, None, self.cache)
        self.assertFalse(self.destination.exists())
        self.assertFalse(self.part.exists())
        self.assertFalse(self.meta.exists())

    def test_no_strong_etag_full_download_is_verified_without_partial_cache(self):
        response = Response(PAYLOAD, headers={"Content-Length": str(SIZE), "ETag": 'W/"weak"'})
        with patch.object(sa, "_open", return_value=response) as opener:
            result = sa._download_resumable(URL, self.destination, SIZE, DIGEST, None, self.cache)
        self.assertEqual(result, (SIZE, DIGEST))
        self.assertEqual(opener.call_count, 1)
        self.assertFalse(self.part.exists())
        self.assertFalse(self.meta.exists())

    def test_existing_complete_cache_is_rehashed_without_http(self):
        self.first_partial(4)
        with patch.object(sa, "_open", return_value=self.resume_response(4)):
            sa._download_resumable(URL, self.destination, SIZE, DIGEST, None, self.cache)
        self.destination.unlink()
        with patch.object(sa, "_open") as opener:
            sa._download_resumable(URL, self.destination, SIZE, DIGEST, None, self.cache)
        opener.assert_not_called()
        self.assertEqual(self.destination.read_bytes(), PAYLOAD)

    def test_failed_extraction_leaves_only_partial_not_install(self):
        bad = b"officially hashed but not a valid zip"
        digest = hashlib.sha256(bad).hexdigest()
        row = {"id":"asset:1:2", "kind":"release", "version":"v1", "asset_name":"Server.zip",
               "size":len(bad), "sha":digest, "url":URL}
        project = {"id":"fixture", "repo":"owner/repo", "engine":"SS14"}
        response = Response(bad, headers={"Content-Length": str(len(bad)), "ETag": ETAG})
        with patch.object(sa, "choices", return_value=[row]), patch.object(sa, "_open", return_value=response):
            with self.assertRaises(sa.AcquisitionError):
                sa.acquire(project, row["id"], self.base, None)
        key, _ = sa._cache_identity(URL, digest, len(bad))
        self.assertEqual((self.cache / (key + ".part")).read_bytes(), bad)
        self.assertFalse(any(p.name.startswith(".station-acquire-") for p in self.base.iterdir()))
        self.assertFalse(any(p.name.startswith("fixture-v1-") for p in self.base.iterdir()))

    def test_successful_install_removes_completed_duplicate_cache(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as z:
            z.writestr("Content.Server.dll", b"fixture only")
        data = stream.getvalue()
        digest = hashlib.sha256(data).hexdigest()
        row = {"id":"asset:1:2", "kind":"release", "version":"v1", "asset_name":"Server.zip",
               "size":len(data), "sha":digest, "url":URL}
        project = {"id":"fixture", "repo":"owner/repo", "engine":"SS14"}
        response = Response(data, headers={"Content-Length": str(len(data)), "ETag": ETAG})
        with patch.object(sa, "choices", return_value=[row]), patch.object(sa, "_open", return_value=response):
            try:
                result = sa.acquire(project, row["id"], self.base, None)
            except sa.AcquisitionError as exc:
                if "atomic" in str(exc).lower():
                    self.skipTest("Filesystem lacks atomic no-replace publish")
                raise
        self.assertEqual((Path(result["runtime"]) / "Content.Server.dll").read_bytes(), b"fixture only")
        key, _ = sa._cache_identity(URL, digest, len(data))
        self.assertFalse((self.cache / (key + ".part")).exists())
        self.assertFalse((self.cache / (key + ".json")).exists())


if __name__ == "__main__":
    unittest.main()
