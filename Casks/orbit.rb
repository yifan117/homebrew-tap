cask "orbit" do
  version "0.2.10-beta.20.3"
  sha256 "0a14d762f5f7386019c13a934c1b85c35201ed162ed6aa9643539a3f37657377"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Orbit.app"
end
