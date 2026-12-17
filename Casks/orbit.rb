cask "orbit" do
  version "0.2.6-beta.16.2"
  sha256 "56df93f50e99e620249770f4d0deac65d00f8e5cb65f929ac1d4663d8d7fb757"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
