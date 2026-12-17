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

`--greedy` includes apps that update themselves. A newer cask must first be published here. To remove only the app, leaving its settings intact:

```sh
brew uninstall --cask yifan117/tap/orbit
```

If Orbit is already installed manually, use its in-app updater or move that copy aside before installing with Homebrew. Homebrew deliberately refuses to overwrite an existing unmanaged app. Do not disable Gatekeeper or remove quarantine to install Orbit.

## Maintainers

For each public Orbit release, update `version` and `sha256` in `Casks/orbit.rb` to the immutable GitHub release asset. Verify its Developer ID signature, stapled notarisation ticket and Gatekeeper acceptance before committing. Never point the cask at an unreleased development build or a mutable download endpoint.

Run `brew style Casks/orbit.rb`, `brew audit --cask yifan117/tap/orbit` and `brew fetch --cask yifan117/tap/orbit`. Test installation in an empty app directory and confirm `Orbit.app` appears there. Publish the cask only after the release asset is public.

The cask definition is MIT licensed. Orbit itself is [GPL-3.0-or-later](https://github.com/yifan117/yq-orbit/blob/main/LICENSE).
