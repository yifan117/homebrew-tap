cask "orbit" do
  version "0.2.11-beta.21"
  sha256 "400978238b334c475b8b6a7d10f7ee10b32368a890692378477a2db325ef98bd"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
