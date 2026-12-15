"""Fail closed if distribution settings or vendored inputs do not match the plan."""
from pathlib import Path
import hashlib
import json
import plistlib
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]

def main():
    lock = json.loads((ROOT / "upstream-lock.json").read_text())
    assert lock["sidestore"]["commit"] == "613382511840fe3a8bcbb604eeb16edee492ce8e"
    assert lock["stikdebug"]["commit"] == "4bdfc92aa7cebd7a534f1e1ef56415f5727402de"
    ddi = json.loads((ROOT / 'AltStore/LocationAssistant/AssistantDDIManifest.json').read_text())
    assert ddi == lock['developer_disk_image'], 'Bundled DDI manifest differs from the pinned source'
    assert len(ddi['files']) == 8 and all('/' + ddi['commit'] + '/' in x['url'] for x in ddi['files'])
    resolved = ROOT / "AltStore.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved"
    assert hashlib.sha256(resolved.read_bytes()).hexdigest() == lock["swiftpm_resolved_sha256"], "Transitive dependency lock changed"
    library = ROOT / "Vendor/idevice/libidevice_ffi.a"
    assert hashlib.sha256(library.read_bytes()).hexdigest() == lock["stikdebug"]["ffi_sha256"]
    plist = plistlib.loads((ROOT / "AltStore/Info.plist").read_bytes())
    assert "ALTDeviceID" not in plist and "ALTPairingFile" not in plist, "Do not embed device or pairing secrets"
    assert "location" in plist["UIBackgroundModes"]
    assert plist["CFBundleDisplayName"] == "定位助手"
    assert "CFBundleDocumentTypes" not in plist
    assert "BASE_BUNDLE_ID = com.locationassistant.personal" in (ROOT / "Build.xcconfig").read_text()
    assert "MARKETING_VERSION = 0.2.6" in (ROOT / "Build.xcconfig").read_text()
    assert "CURRENT_PROJECT_VERSION = 10" in (ROOT / "Build.xcconfig").read_text()
    assert (ROOT / "AltStore/Managing Apps/AssistantAppManagerBridge.swift").is_file()
    launch = (ROOT / "AltStore/LaunchViewController.swift").read_text()
    assert "updateAllSources" not in launch and "DatabaseManager.shared.start" not in launch
    assert "signIn(" not in launch and "SideJITManager" not in launch
    storyboard = ET.parse(ROOT / "AltStore/iOS/Main.storyboard")
    tabs = storyboard.find('.//tabBarController[@storyboardIdentifier="tabBarController"]')
    assert tabs is not None
    assert not tabs.findall('./connections/segue[@relationship="viewControllers"]'), "Old store pages must not load during assistant startup"
    app_delegate = (ROOT / "AltStore/AppDelegate.swift").read_text()
    assert "await AppBootManager.shared.performBootSequence()" not in app_delegate
    assert "await AnisetteServersManager.shared.performDailySyncIfNeeded()" not in app_delegate
    assert '"com.SideStore.SideStore"' not in (ROOT / "Shared/Extensions/Bundle+AltStore.swift").read_text()
    for name in ["AltStore/Resources/ReleaseEntitlements.plist", "AltWidget/Resources/ReleaseEntitlements.plist"]:
        assert "com.SideStore.SideStore" not in (ROOT / name).read_text()
    for path in ROOT.rglob("*.plist"):
        if ".build" in path.parts or "Dependencies" in path.parts: continue
        try: plistlib.loads(path.read_bytes())
        except Exception as error: raise AssertionError(f"Invalid plist: {path.relative_to(ROOT)}") from error
    print("Pinned input, package identity, pairing privacy and plist checks passed")

if __name__ == "__main__": main()
