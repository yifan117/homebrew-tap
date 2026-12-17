# Yifan's Homebrew tap

Install the free, open-source Orbit for Mac using Homebrew:

```sh
brew install --cask yifan117/tap/orbit
```

Apple silicon and macOS 14 or later are required. This is the publisher's tap, separate from Homebrew's central cask repository. The cask downloads the same signed and notarised app available from [getorbitmac.com](https://getorbitmac.com/#install). No purchase or account is required.

## Updates and removal

Orbit has signed in-app updates. You can also check the tap and upgrade with:

```sh
brew update
brew upgrade --cask --greedy yifan117/tap/orbit
```

`--greedy` includes apps that update themselves. This tap checks for published Orbit releases every 15 minutes and updates the cask after validating the download and Apple's signing approvals. To remove only the app, leaving its settings intact:

```sh
brew uninstall --cask yifan117/tap/orbit
```

If Orbit is already installed manually, use its in-app updater or move that copy aside before installing with Homebrew. Homebrew deliberately refuses to overwrite an existing unmanaged app. Do not disable Gatekeeper or remove quarantine to install Orbit.

## Maintainers

The [Homebrew release workflow](https://github.com/yifan117/yq-orbit/actions/workflows/homebrew.yml) in Orbit's source repository runs when a release is published. It uses a deploy key restricted to writing this tap; the private key is stored only as an encrypted Actions secret in the source repository. It runs on GitHub, independently of the developer's Mac. No personal access token or third-party service is needed.

The [Sync Orbit release workflow](https://github.com/yifan117/homebrew-tap/actions/workflows/sync-release.yml) also checks the official public release API every 15 minutes as a fallback for late asset uploads and retries. Both paths include published betas as well as stable releases, ignore drafts and incomplete uploads, and never downgrade the cask version.

For each new version, it downloads `orbit-mac.zip`, compares the computed SHA-256 with GitHub's asset digest, stages the cask, and performs a clean Homebrew install on macOS. Before publishing, it verifies the app's strict code signature, expected bundle ID and Developer ID team, version, Apple silicon architecture, supported macOS minimum, stapled notarisation ticket and Gatekeeper acceptance. A failure leaves the published cask unchanged. It also verifies the DMG checksum, signature, notarisation, Gatekeeper acceptance, Applications shortcut and Finder layout, then compares its app signature to the installed ZIP app. Both assets must be fully uploaded. An existing version's archive or installer cannot silently be replaced with a different checksum.

Publish signed releases in `yifan117/yq-orbit` using a `vX.Y.Z` or `vX.Y.Z-prerelease` tag and the immutable asset names `orbit-mac.zip`, `Orbit.dmg` and `orbit.xml`. Website downloads use the signed DMG, while Homebrew and Sparkle retain the ZIP. The current compatibility guard expects macOS 14.0; update and review the cask/workflow together if a future release changes that requirement or signing identity. Never point the cask at an unreleased development build or a mutable download endpoint.

To check immediately after a release, or to test all checks without publishing another version:

```sh
gh workflow run sync-release.yml --repo yifan117/homebrew-tap
gh workflow run sync-release.yml --repo yifan117/homebrew-tap -f verify_current=true
```

The verification-only run does not create a commit when already current. The workflow validates everything before its own push because GitHub's built-in token does not trigger another push workflow. A concurrent manual edit can cause the push to fail safely; the next check retries against the current branch.

## Website downloads and version

After validating the app, the release pipeline writes `release.json` with the installed app's version/build, immutable ZIP URL and checksum, plus a verified optional DMG installer object, and commits it alongside the cask. A successful check of changed release metadata requests a website build using a dedicated Netlify hook. The website renders its visible version, release links and download redirect from that manifest in one deployment.

The scheduled fallback also checks the website's published `/release.json` and requests a build only when its release metadata is stale. It retries failed deployments on later checks without starting a build for an already-current site. The hook is stored as `NETLIFY_ORBIT_RELEASE_HOOK` in this repository's Actions secrets. It can trigger this website's build and does not provide access to Netlify account settings. To rotate it, replace the corresponding Netlify build hook and Actions secret together.

Website deployments preserve existing signed Sparkle feeds and their pinned archives. Signing and publishing in-app update feeds remains part of the app release process.

GitHub schedules can be delayed, and GitHub disables scheduled workflows in public repositories after 60 days without repository activity. Check the fallback workflow remains enabled as part of each release. See [GitHub's schedule limits](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule). The release-published event path does not depend on the schedule.

To rotate the release credential, replace the tap's `Orbit release sync` write deploy key and the source repository's `ORBIT_HOMEBREW_DEPLOY_KEY` Actions secret together. It does not grant access to any other repository. Removing it disables the event path; scheduled checks continue with GitHub's own token.

Run `brew style Casks/orbit.rb`, `brew audit --cask yifan117/tap/orbit` and `brew fetch --cask yifan117/tap/orbit`. Test installation in an empty app directory and confirm `Orbit.app` appears there. Publish the cask only after the release asset is public.

The cask definition is MIT licensed. Orbit itself is [GPL-3.0-or-later](https://github.com/yifan117/yq-orbit/blob/main/LICENSE).
