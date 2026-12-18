cask "orbit" do
  version "0.2.10-beta.20"
  sha256 "d41521f4f841da67a14eb0000be3e3e009af596dd0d9682e3155ce7e62f7d306"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
