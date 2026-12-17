import importlib.util
import io
import os
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("sync_release", Path(__file__).parents[1] / "scripts/sync_release.py")
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)
CURRENT = "0.2.4-beta.14"
SHA = "a" * 64
CASK = f'cask "orbit" do\n  version "{CURRENT}"\n  sha256 "{SHA}"\n  app "Orbit.app"\nend\n'


def release(version, **overrides):
    record = {
        "tag_name": "v" + version,
        "draft": False,
        "prerelease": "-" in version,
        "published_at": "2026-12-17T06:00:00Z",
        "assets": [{"name": "orbit-mac.zip", "state": "uploaded", "digest": "sha256:" + SHA, "size": 3,
                    "browser_download_url": f"https://github.com/{sync.REPO}/releases/download/v{version}/orbit-mac.zip"}],
    }
    record["assets"].append({"name": "Orbit.dmg", "state": "uploaded", "digest": "sha256:" + SHA, "size": 3,
                             "browser_download_url": f"https://github.com/{sync.REPO}/releases/download/v{version}/Orbit.dmg"})
    return {**record, **overrides}


class ReleaseSyncTests(unittest.TestCase):
    def test_numeric_beta_order_and_stable_promotion(self):
        versions = ["0.2.4-beta.9", "0.2.4-beta.14", "0.2.4-rc.1", "0.2.4", "0.2.5-beta.1", "0.3.0", "1.0.0"]
        self.assertEqual(sorted(reversed(versions), key=sync.version_key), versions)

    def test_invalid_tags_and_shell_content(self):
        for invalid in ('0.2.4";exit', "01.2.3", "1.2.3-beta.01", "1.2", "1.2.3\nfoo", "1.2.3-$(id)"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                sync.version_key(invalid)

    def test_uses_newest_version_not_api_or_publication_order(self):
        records = [release("0.2.4"), release("0.2.5-beta.10"), release("0.2.5-beta.9")]
        self.assertEqual(sync.choose_release(records, CURRENT)["version"], "0.2.5-beta.10")

    def test_never_selects_drafts_unpublished_or_incomplete_releases(self):
        records = [release("9.0.0", draft=True), release("8.0.0", published_at=None), release("7.0.0", assets=[])]
        uploading = release("6.0.0")
        uploading["assets"][0]["state"] = "uploading"
        self.assertIsNone(sync.choose_release(records + [uploading, release(CURRENT)], CURRENT))

    def test_release_waits_for_its_installer_upload(self):
        record = release("0.2.5")
        record["assets"] = record["assets"][:1]
        self.assertIsNone(sync.choose_release([record], CURRENT))

    def test_no_downgrade_or_repeat_download(self):
        with patch.object(sync, "download_digest", side_effect=AssertionError("Unexpected download")):
            result = sync.discover(CASK, [release("0.2.3"), release(CURRENT)], downloader=sync.download_digest)
        self.assertFalse(result["changed"])
        self.assertNotIn("verify", result)

    def test_published_prereleases_are_included(self):
        self.assertTrue(sync.discover(CASK, [release("0.2.5-beta.15")], downloader=lambda *_: SHA)["changed"])

    def test_download_must_match_github_digest(self):
        with self.assertRaisesRegex(ValueError, "does not match GitHub"):
            sync.discover(CASK, [release("0.2.5")], downloader=lambda *_: "b" * 64)

    def test_replaced_current_asset_is_rejected(self):
        replacement = release(CURRENT)
        replacement["assets"][0]["digest"] = "sha256:" + "b" * 64
        with self.assertRaisesRegex(ValueError, "replaced"):
            sync.discover(CASK, [replacement], verify_current=True, downloader=lambda *_: "b" * 64)

    def test_current_release_full_verification_is_idempotent(self):
        result = sync.discover(CASK, [release(CURRENT)], verify_current=True, downloader=lambda *_: SHA)
        self.assertFalse(result["changed"])
        self.assertTrue(result["verify"])
        self.assertEqual(sync.apply(CASK, CURRENT, SHA), CASK)

    def test_rejects_external_asset_url(self):
        record = release("0.2.5")
        record["assets"][0]["browser_download_url"] = "https://example.com/Orbit.zip"
        with self.assertRaisesRegex(ValueError, "official Orbit"):
            sync.choose_release([record], CURRENT)

    def test_rejects_missing_digest_and_invalid_size(self):
        for field, value in (("digest", None), ("digest", "sha256:bad"), ("size", 0), ("size", sync.MAX_SIZE + 1)):
            record = release("0.2.5")
            record["assets"][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                sync.choose_release([record], CURRENT)

    def test_new_cask_changes_only_version_and_digest(self):
        next_cask = sync.apply(CASK, "0.2.5-beta.15", "b" * 64)
        self.assertEqual(next_cask, CASK.replace(CURRENT, "0.2.5-beta.15").replace(SHA, "b" * 64))
        self.assertEqual(sync.cask_values(next_cask), ("0.2.5-beta.15", "b" * 64))

    def test_cannot_apply_downgrade_replacement_or_bad_digest(self):
        for version, digest in (("0.2.3", SHA), (CURRENT, "b" * 64), ("0.2.5", "invalid")):
            with self.subTest(version=version), self.assertRaises(ValueError):
                sync.apply(CASK, version, digest)

    def test_invalid_cask_is_not_modified(self):
        with self.assertRaises(ValueError):
            sync.apply(CASK + '  version "1.0.0"\n', "2.0.0", SHA)

    def test_download_size_is_bounded_and_token_is_not_sent(self):
        with patch.dict(os.environ, {"GITHUB_TOKEN": "fixture-token"}):
            with patch.object(sync.urllib.request, "urlopen", return_value=io.BytesIO(b"abc")) as request:
                self.assertEqual(sync.download_digest("https://github.com/test", 3), sync.hashlib.sha256(b"abc").hexdigest())
                self.assertIsInstance(request.call_args.args[0], str)  # No API Authorization header.
        for content, expected in ((b"ab", 3), (b"abcd", 3)):
            with patch.object(sync.urllib.request, "urlopen", return_value=io.BytesIO(content)), self.assertRaises(ValueError):
                sync.download_digest("https://github.com/test", expected)

    def test_api_pagination_does_not_drop_older_releases(self):
        first = [release("0.2.3")] * 100
        last = [release("0.2.5")]
        with patch.object(sync.urllib.request, "urlopen", side_effect=[io.BytesIO(sync.json.dumps(first).encode()), io.BytesIO(sync.json.dumps(last).encode())]):
            self.assertEqual(len(sync.fetch_releases()), 101)


if __name__ == "__main__":
    unittest.main()
