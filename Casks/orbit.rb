cask "orbit" do
  version "0.2.6-beta.16.1"
  sha256 "dee76346d66a904e476e200c415c06d00dc4b856db21fc5ddd8930f749bf519d"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
