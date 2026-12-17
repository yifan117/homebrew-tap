cask "orbit" do
  version "0.2.6-beta.16"
  sha256 "177a8a5bbc6d5f4261d100765c40f7d5b355e832a17144fb607a8cf3af1a8443"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
