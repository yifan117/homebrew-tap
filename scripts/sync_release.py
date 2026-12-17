#!/usr/bin/env python3
"""Synchronise the cask with immutable, published Orbit release assets."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.request

REPO = "yifan117/yq-orbit"
VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?")
SHA256 = re.compile(r"[0-9a-f]{64}")
MAX_SIZE = 256 * 1024 * 1024


def version_key(version):
    match = VERSION.fullmatch(version)
    if not match:
        raise ValueError("Expected X.Y.Z or X.Y.Z-prerelease version")
    prerelease = match[4]
    parts = []
    for part in prerelease.split(".") if prerelease else []:
        if part.isdigit() and len(part) > 1 and part.startswith("0"):
            raise ValueError("Invalid numeric prerelease identifier")
        parts.append((0, int(part)) if part.isdigit() else (1, part))
    return tuple(int(match[i]) for i in (1, 2, 3)), prerelease is None, tuple(parts)


def cask_values(text):
    versions = re.findall(r'^  version "([^"]+)"$', text, re.M)
    hashes = re.findall(r'^  sha256 "([0-9a-f]{64})"$', text, re.M)
    if len(versions) != 1 or len(hashes) != 1:
        raise ValueError("Expected exactly one pinned cask version and checksum")
    version_key(versions[0])
    return versions[0], hashes[0]


def choose_release(releases, current, verify_current=False):
    candidates = []
    for release in releases:
        if release.get("draft") or not release.get("published_at"):
            continue
        tag = release.get("tag_name", "")
        if not tag.startswith("v"):
            continue
        version = tag[1:]
        try:
            key = version_key(version)
        except ValueError:
            continue
        if key < version_key(current) or (key == version_key(current) and not verify_current):
            continue
        assets = [a for a in release.get("assets", []) if a.get("name") == "orbit-mac.zip" and a.get("state") == "uploaded"]
        if not assets:
            continue  # A release can be published before its archive finishes uploading.
        installers = [a for a in release.get("assets", []) if a.get("name") == "Orbit.dmg" and a.get("state") == "uploaded"]
        if not installers:
            continue  # Keep the last complete release until its drag-to-install image is uploaded.
        if len(assets) != 1:
            raise ValueError("Ambiguous Orbit release asset")
        asset = assets[0]
        url = f"https://github.com/{REPO}/releases/download/{tag}/orbit-mac.zip"
        if asset.get("browser_download_url") != url:
            raise ValueError("Release asset must belong to the official Orbit repository")
        digest = asset.get("digest", "") or ""
        if not digest.startswith("sha256:") or not SHA256.fullmatch(digest[7:]):
            raise ValueError("GitHub release asset must have a SHA-256 digest")
        size = asset.get("size", 0)
        if not isinstance(size, int) or not 0 < size <= MAX_SIZE:
            raise ValueError("Unexpected Orbit archive size")
        installer = installers[0]
        installer_digest = installer.get("digest", "") or ""
        if len(installers) != 1 or installer.get("browser_download_url") != f"https://github.com/{REPO}/releases/download/{tag}/Orbit.dmg" or not installer_digest.startswith("sha256:") or not SHA256.fullmatch(installer_digest[7:]):
            raise ValueError("Invalid official Orbit disk image")
        candidates.append((key, {"version": version, "sha256": digest[7:], "url": url, "size": size, "installer_sha256": installer_digest[7:]}))
    return max(candidates, key=lambda item: item[0])[1] if candidates else None


def download_digest(url, size):
    digest = hashlib.sha256()
    total = 0
    # Never forward the API token to release downloads or their CDN redirects.
    with urllib.request.urlopen(url, timeout=60) as response:
        while chunk := response.read(1024 * 1024):
            total += len(chunk)
            if total > size or total > MAX_SIZE:
                raise ValueError("Archive exceeds advertised size")
            digest.update(chunk)
    if total != size:
        raise ValueError("Archive does not match advertised size")
    return digest.hexdigest()


def discover(text, releases, verify_current=False, downloader=download_digest):
    current, current_sha = cask_values(text)
    candidate = choose_release(releases, current, verify_current)
    if candidate is None:
        return {"changed": False, "version": current}
    if downloader(candidate["url"], candidate["size"]) != candidate["sha256"]:
        raise ValueError("Downloaded archive does not match GitHub's SHA-256")
    if candidate["version"] == current and candidate["sha256"] != current_sha:
        raise ValueError("Published release was replaced; refusing to change an existing version's checksum")
    return {"changed": candidate["version"] != current, "verify": True, **candidate}


def apply(text, version, digest):
    current, current_sha = cask_values(text)
    if not SHA256.fullmatch(digest):
        raise ValueError("Invalid SHA-256")
    if version_key(version) < version_key(current):
        raise ValueError("Refusing to downgrade Orbit")
    if version_key(version) == version_key(current):
        if version != current or digest != current_sha:
            raise ValueError("Refusing to replace an existing version")
        return text
    text = re.sub(r'^  version "[^"]+"$', f'  version "{version}"', text, count=1, flags=re.M)
    return re.sub(r'^  sha256 "[0-9a-f]{64}"$', f'  sha256 "{digest}"', text, count=1, flags=re.M)


def fetch_releases():
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "orbit-homebrew-release-sync", "X-GitHub-Api-Version": "2022-11-28"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    releases = []
    for page in range(1, 11):
        request = urllib.request.Request(f"https://api.github.com/repos/{REPO}/releases?per_page=100&page={page}", headers=headers)
        with urllib.request.urlopen(request, timeout=30) as response:
            batch = json.load(response)
        if not isinstance(batch, list):
            raise ValueError("Unexpected GitHub release response")
        releases.extend(batch)
        if len(batch) < 100:
            return releases
    raise ValueError("Release pagination limit reached; refusing a partial result")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cask", type=Path, default=Path("Casks/orbit.rb"))
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check")
    check.add_argument("--verify-current", action="store_true")
    update = commands.add_parser("apply")
    update.add_argument("--version", required=True)
    update.add_argument("--sha256", required=True)
    args = parser.parse_args()
    text = args.cask.read_text()
    if args.command == "apply":
        updated = apply(text, args.version, args.sha256)
        if updated != text:
            args.cask.write_text(updated)
        return
    result = discover(text, fetch_releases(), args.verify_current)
    print(json.dumps(result, sort_keys=True))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as output:
            for key in ("changed", "verify", "version", "sha256", "installer_sha256"):
                value = result.get(key, False if key in ("changed", "verify") else "")
                output.write(f"{key}={str(value).lower() if isinstance(value, bool) else value}\n")


if __name__ == "__main__":
    main()
