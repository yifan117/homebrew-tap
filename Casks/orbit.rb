cask "orbit" do
  version "0.2.8-beta.18.1"
  sha256 "8c48c6c8e5a4eac29b4d874720b501607a8ee705d18fb6b0a4b1c0878ab4b0c5"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
