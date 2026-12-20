cask "orbit" do
  version "0.2.13-beta.23"
  sha256 "dae244adbc50c30cc52bbb8c999c0d7bdc86305193eca6e8e390e21e4a8974f4"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
