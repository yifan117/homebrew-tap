cask "orbit" do
  version "0.2.8-beta.18.2"
  sha256 "a4c1c2276c9bb8b9d48187f7473d3f3c1e642be1407af906765c7d6ac9adf7e9"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
