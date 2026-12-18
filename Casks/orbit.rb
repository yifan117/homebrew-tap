cask "orbit" do
  version "0.2.10-beta.20.1"
  sha256 "6dcd4293c17bee792f0de915ee854def61e8b5f6698c2a42a375456a7cd4aa8d"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
