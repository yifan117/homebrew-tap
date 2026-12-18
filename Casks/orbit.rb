cask "orbit" do
  version "0.2.10-beta.20.2"
  sha256 "54bfc003f22555efdf53185ebda97a278d30f14f0e0f4e88757b7ecee403cdbf"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
