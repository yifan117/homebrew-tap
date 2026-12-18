cask "orbit" do
  version "0.2.8-beta.18"
  sha256 "90dad2f94cbcef9bba624e6b3cc7e27b12b0c2c57f2cafcdda91b675846cdb3b"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
