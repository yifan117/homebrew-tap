cask "orbit" do
  version "0.2.7-beta.17.1"
  sha256 "869f1150eb2af145619ffc5fb0e31d2d8b45fbe7488beeccc99711c358fcc852"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
