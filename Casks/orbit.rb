cask "orbit" do
  version "0.2.12-beta.22"
  sha256 "1783ded2d0207290f74b75ed3c22ccc66b2766a457fe347d3e887b3ad6f9dcf4"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
