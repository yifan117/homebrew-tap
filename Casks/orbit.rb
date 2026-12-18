cask "orbit" do
  version "0.2.7-beta.17"
  sha256 "cb31b30ad9fbd7cb9fdb25638fea285ec5f940bc15e06fa084c89548e4871ce3"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
