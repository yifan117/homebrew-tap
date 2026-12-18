cask "orbit" do
  version "0.2.9-beta.19"
  sha256 "d87739990c8b1064ed6c82a4d946dc4ff8c3cc414570dd29eb60f773906d478c"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
