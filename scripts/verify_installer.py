#!/usr/bin/env python3
"""Verify the public DMG and bind it to the exact app installed from the ZIP."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import urllib.request

from sync_release import REPO, SHA256, MAX_SIZE


def installer_asset(release, version):
    assets = [a for a in release.get("assets", []) if a.get("name") == "Orbit.dmg" and a.get("state") == "uploaded"]
    if len(assets) != 1:
        raise ValueError("Published releases need exactly one complete Orbit.dmg")
    asset = assets[0]
    url = f"https://github.com/{REPO}/releases/download/v{version}/Orbit.dmg"
    digest = asset.get("digest", "") or ""
    if asset.get("browser_download_url") != url or not digest.startswith("sha256:") or not SHA256.fullmatch(digest[7:]):
        raise ValueError("Invalid official installer URL or SHA-256")
    size = asset.get("size", 0)
    if type(size) is not int or not 0 < size <= MAX_SIZE:
        raise ValueError("Invalid installer size")
    return {"type": "dmg", "downloadURL": url, "sha256": digest[7:], "size": size}


def run(*args, capture=False):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE if capture else None, stderr=subprocess.STDOUT if capture else None).stdout


def signing(path):
    return run("codesign", "-dvvv", str(path), capture=True)


def main():
    expected_app = Path(sys.argv[1])
    manifest_file = Path("release.json")
    manifest = json.loads(manifest_file.read_text())
    version = manifest["version"]
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "orbit-installer-verification"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    request = urllib.request.Request(f"https://api.github.com/repos/{REPO}/releases/tags/v{version}", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        release = json.load(response)
    if release.get("draft") or not release.get("published_at"):
        raise ValueError("Installer release is not public")
    installer = installer_asset(release, version)
    discovery_sha = os.environ.get("ORBIT_INSTALLER_SHA256")
    if discovery_sha and discovery_sha != installer["sha256"]:
        raise ValueError("Installer changed since release discovery")
    previous_file = Path(os.environ["RUNNER_TEMP"]) / "previous-release.json"
    if previous_file.exists():
        previous = json.loads(previous_file.read_text())
        if previous.get("version") == version and previous.get("installer") and previous["installer"] != installer:
            raise ValueError("Refusing to replace an already published installer")
    with tempfile.TemporaryDirectory(prefix="orbit-installer-", dir=os.environ["RUNNER_TEMP"]) as directory:
        image = Path(directory) / "Orbit.dmg"
        digest = hashlib.sha256()
        total = 0
        # No API authentication is forwarded to the download host or CDN.
        with urllib.request.urlopen(installer["downloadURL"], timeout=60) as source, image.open("wb") as target:
            while chunk := source.read(1024 * 1024):
                total += len(chunk)
                if total > installer["size"]:
                    raise ValueError("Installer exceeds its advertised size")
                target.write(chunk)
                digest.update(chunk)
        if total != installer["size"] or digest.hexdigest() != installer["sha256"]:
            raise ValueError("Installer checksum or size mismatch")
        run("codesign", "--verify", "--strict", "-R", '=anchor apple generic and certificate leaf[subject.OU] = "3DGB376AF8"', str(image))
        run("xcrun", "stapler", "validate", str(image))
        run("spctl", "--assess", "--type", "open", "--context", "context:primary-signature", "--verbose=2", str(image))
        run("hdiutil", "verify", str(image))
        mount = Path(directory) / "volume"
        mount.mkdir()
        attached = False
        try:
            run("hdiutil", "attach", "-readonly", "-nobrowse", "-noautoopen", "-mountpoint", str(mount), str(image))
            attached = True
            link = mount / "Applications"
            if not link.is_symlink() or os.readlink(link) != "/Applications" or not (mount / ".DS_Store").is_file():
                raise ValueError("Installer is missing the drag-to-Applications layout")
            app = mount / "Orbit.app"
            run("codesign", "--verify", "--deep", "--strict", str(app))
            run("xcrun", "stapler", "validate", str(app))
            run("spctl", "--assess", "--type", "execute", "--verbose=2", str(app))
            source_hash = re.search(r"^CDHash=(\w+)$", signing(expected_app), re.M)
            image_hash = re.search(r"^CDHash=(\w+)$", signing(app), re.M)
            if not source_hash or not image_hash or source_hash[1] != image_hash[1]:
                raise ValueError("DMG app differs from the verified ZIP app")
        finally:
            if attached:
                run("hdiutil", "detach", str(mount))
    manifest["installer"] = installer
    manifest_file.write_text(json.dumps(manifest, indent=2) + "\n")
    print("Verified DMG, Applications shortcut, notarisation and exact app identity.")


if __name__ == "__main__":
    main()
