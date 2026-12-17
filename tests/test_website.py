import io
import json
from pathlib import Path
import plistlib
import sys
import tempfile
import unittest
import urllib.error

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from refresh_website import refresh, WEBSITE
from release_manifest import manifest
from verify_installer import installer_asset

HOOK = "https://api.netlify.com/build_hooks/" + "a" * 24
EXPECTED = {"version": "0.2.5-beta.15", "sha256": "b" * 64, "build": "24"}


class Reply(io.BytesIO):
    status = 200


class WebsiteTests(unittest.TestCase):
    def test_matching_website_does_not_request_a_build(self):
        calls = []
        def opener(request, **kwargs):
            calls.append(request)
            return Reply(json.dumps(EXPECTED).encode())
        self.assertFalse(refresh(EXPECTED, HOOK, opener))
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0].full_url, WEBSITE)

    def test_stale_website_requests_exactly_one_build(self):
        calls = []
        def opener(request, **kwargs):
            calls.append(request)
            return Reply(b'{}')
        self.assertTrue(refresh(EXPECTED, HOOK, opener))
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[1].full_url, HOOK)
        self.assertEqual(calls[1].get_method(), "POST")

    def test_missing_manifest_bootstraps_but_outage_does_not_trigger_build_storms(self):
        calls = []
        def opener(request, **kwargs):
            calls.append(request)
            if request.get_method() == "GET":
                raise urllib.error.HTTPError(WEBSITE, 404, "Not Found", {}, None)
            return Reply(b'{}')
        self.assertTrue(refresh(EXPECTED, HOOK, opener))
        def outage(*args, **kwargs):
            raise urllib.error.HTTPError(WEBSITE, 503, "Unavailable", {}, None)
        with self.assertRaises(RuntimeError):
            refresh(EXPECTED, HOOK, outage)

    def test_adding_an_installer_to_the_same_version_refreshes_the_site(self):
        expected = {**EXPECTED, "installer": {"type": "dmg", "sha256": "c" * 64}}
        calls = []
        def opener(request, **kwargs):
            calls.append(request)
            return Reply(json.dumps(EXPECTED).encode())
        self.assertTrue(refresh(expected, HOOK, opener))
        self.assertEqual(len(calls), 2)

    def test_installer_metadata_is_pinned_to_the_official_version(self):
        version = EXPECTED["version"]
        asset = {"name": "Orbit.dmg", "state": "uploaded", "size": 100, "digest": "sha256:" + "c" * 64,
                 "browser_download_url": f"https://github.com/yifan117/yq-orbit/releases/download/v{version}/Orbit.dmg"}
        self.assertEqual(installer_asset({"assets": [asset]}, version)["type"], "dmg")
        for patch in ({"browser_download_url": "https://evil.test/Orbit.dmg"}, {"digest": "invalid"}, {"size": 0}):
            with self.assertRaises(ValueError):
                installer_asset({"assets": [{**asset, **patch}]}, version)

    def test_invalid_hook_cannot_receive_a_request(self):
        with self.assertRaises(ValueError):
            refresh(EXPECTED, "https://evil.test/hook", lambda *_args, **_kwargs: Reply(b'{}'))

    def test_manifest_contains_the_installed_apps_actual_version_and_build(self):
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory) / "Orbit.app"
            (app / "Contents").mkdir(parents=True)
            info = {"CFBundleVersion": "24", "CFBundleShortVersionString": "0.2.5", "CFBundleIdentifier": "com.yifan117.Orbit", "LSMinimumSystemVersion": "14.0"}
            plist = app / "Contents/Info.plist"
            plist.write_bytes(plistlib.dumps(info))
            cask = '  version "0.2.5-beta.15"\n  sha256 "' + 'b' * 64 + '"\n'
            value = manifest(app, cask)
            for key, expected in EXPECTED.items():
                self.assertEqual(value[key], expected)
            self.assertTrue(value["downloadURL"].endswith('/v0.2.5-beta.15/orbit-mac.zip'))
            info["CFBundleShortVersionString"] = "0.2.4"
            plist.write_bytes(plistlib.dumps(info))
            with self.assertRaises(ValueError):
                manifest(app, cask)
