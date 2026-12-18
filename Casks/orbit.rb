cask "orbit" do
  version "0.2.8-beta.18.4"
  sha256 "046ce6e1b53b18d8cb1f1ebd28c4fc083cbe8f748c25275a85bd6bcdd22d427e"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
