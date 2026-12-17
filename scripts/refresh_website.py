#!/usr/bin/env python3
"""Rebuild the Orbit website only when its published release metadata is stale."""
import json
import os
from pathlib import Path
import re
import urllib.error
import urllib.request

WEBSITE = "https://getorbitmac.com/release.json"


def refresh(expected, hook, opener=urllib.request.urlopen):
    try:
        request = urllib.request.Request(WEBSITE, headers={"Cache-Control": "no-cache", "User-Agent": "orbit-release-sync"})
        with opener(request, timeout=20) as response:
            current = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise RuntimeError("Could not check the website release; retry on the next sync") from None
        current = {}
    except (OSError, ValueError):
        raise RuntimeError("Could not check the website release; retry on the next sync") from None
    if isinstance(current, dict) and all(current.get(key) == expected.get(key) for key in ("version", "sha256", "build", "installer")):
        return False
    if not re.fullmatch(r"https://api\.netlify\.com/build_hooks/[a-f0-9]{24}", hook or ""):
        raise ValueError("Website build hook is missing or invalid")
    try:
        with opener(urllib.request.Request(hook, data=b"", method="POST"), timeout=30) as response:
            if not 200 <= response.status < 300:
                raise RuntimeError()
    except Exception:
        raise RuntimeError("Website build request failed; retry on the next sync") from None
    return True


if __name__ == "__main__":
    expected = json.loads(Path("release.json").read_text())
    changed = refresh(expected, os.environ.get("NETLIFY_ORBIT_RELEASE_HOOK"))
    print("Requested a website deployment for the verified release." if changed else "Website already matches the verified release; no build requested.")
