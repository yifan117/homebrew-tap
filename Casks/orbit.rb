cask "orbit" do
  version "0.2.8-beta.18.3"
  sha256 "9d3e90d63f72719ca52d917b1c29e61b9a197390ad2a30ab743cc68a60d8f76f"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
