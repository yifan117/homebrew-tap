#!/usr/bin/env python3
"""Write release metadata only after verify_cask.sh validates the installed app."""
import json
from pathlib import Path
import plistlib
import re
import sys

from sync_release import REPO, cask_values


def manifest(app, cask):
    version, digest = cask_values(cask)
    with (Path(app) / "Contents/Info.plist").open("rb") as source:
        info = plistlib.load(source)
    short = version.split("-")[0]
    build = str(info["CFBundleVersion"])
    if info["CFBundleShortVersionString"] != short or not re.fullmatch(r"[0-9]+", build):
        raise ValueError("Release version does not match the installed app")
    if info["CFBundleIdentifier"] != "com.yifan117.Orbit" or info["LSMinimumSystemVersion"] != "14.0":
        raise ValueError("Unexpected app compatibility or identity")
    return {
        "schema": 1, "version": version, "appVersion": short, "build": build,
        "sha256": digest,
        "downloadURL": f"https://github.com/{REPO}/releases/download/v{version}/orbit-mac.zip",
        "releaseURL": f"https://github.com/{REPO}/releases/tag/v{version}",
        "minimumSystemVersion": "14.0", "architecture": "arm64",
        "bundleIdentifier": "com.yifan117.Orbit", "teamIdentifier": "3DGB376AF8",
    }


if __name__ == "__main__":
    result = manifest(sys.argv[1], Path("Casks/orbit.rb").read_text())
    Path("release.json").write_text(json.dumps(result, indent=2) + "\n")
