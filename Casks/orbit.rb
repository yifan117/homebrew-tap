cask "orbit" do
  version "0.2.4-beta.14.1"
  sha256 "7361a4c79c652079f198b91b43591254bbde92499c51c083b662b5f6fd78f362"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
