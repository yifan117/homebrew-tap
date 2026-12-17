cask "orbit" do
  version "0.2.4-beta.14"
  sha256 "02c39ca51a435904bb5f1c09a455e88c5de0a80989c92549bd70584875c9d6a4"

  url "https://github.com/yifan117/yq-orbit/releases/download/v#{version}/orbit-mac.zip",
      verified: "github.com/yifan117/yq-orbit/"
  name "Orbit"
  desc "Free, open-source notch companion for music, files, focus and Mac tools"
  homepage "https://getorbitmac.com/"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: ">= :sonoma"

  app "Orbit.app"
end
