from pathlib import Path

gradle = Path("hcl92/rev6work/app/build.gradle")
g = gradle.read_text(encoding="utf-8")
if "versionCode 30" not in g or "versionName '0.14.7'" not in g:
    raise SystemExit("Expected 0.14.7 version not found")
g = g.replace("versionCode 30", "versionCode 31", 1)
g = g.replace("versionName '0.14.7'", "versionName '0.15.0'", 1)
gradle.write_text(g, encoding="utf-8")

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")
src = src.replace("HUSSEIN CODE • 0.14.7", "HUSSEIN CODE • 0.15.0")
src = src.replace("بيئة تطوير حسين كود 0.14.7", "بيئة تطوير حسين كود 0.15.0")
main.write_text(src, encoding="utf-8")
print("Version set to 0.15.0 (31)")
