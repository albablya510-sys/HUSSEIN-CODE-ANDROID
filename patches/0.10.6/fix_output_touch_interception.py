from pathlib import Path

ROOT = Path("hcl92/rev6work")
MAIN = ROOT / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
GRADLE = ROOT / "app/build.gradle"

source = MAIN.read_text(encoding="utf-8")
old = "            setTextIsSelectable(true)"
new = """            // Text selection intercepts drag gestures; keep output scroll gestures available.
            setTextIsSelectable(false)
            isLongClickable = false"""
if old not in source:
    raise SystemExit("Expected output text selection setting not found; refusing unsafe edit")
source = source.replace(old, new, 1)
MAIN.write_text(source, encoding="utf-8")

gradle = GRADLE.read_text(encoding="utf-8")
if "versionName '0.10.5'" in gradle:
    gradle = gradle.replace("versionName '0.10.5'", "versionName '0.10.6'", 1)
elif "versionName '0.10.6'" not in gradle:
    raise SystemExit("Could not safely identify current app version")
GRADLE.write_text(gradle, encoding="utf-8")
print("Applied 0.10.6 output gesture fix: disabled text selection and long-click interception")
