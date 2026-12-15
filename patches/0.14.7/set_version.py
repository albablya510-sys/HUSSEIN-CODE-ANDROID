from pathlib import Path
p = Path("hcl92/rev6work/app/build.gradle")
s = p.read_text(encoding="utf-8")
if "versionCode 29" not in s or "versionName '0.14.6'" not in s:
    raise SystemExit("Expected 0.14.6 version not found")
s = s.replace("versionCode 29", "versionCode 30", 1)
s = s.replace("versionName '0.14.6'", "versionName '0.14.7'", 1)
p.write_text(s, encoding="utf-8")
main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")
src = src.replace("HUSSEIN CODE • 0.13.0", "HUSSEIN CODE • 0.14.7")
src = src.replace("بيئة تطوير حسين كود 0.13.0", "بيئة تطوير حسين كود 0.14.7")
main.write_text(src, encoding="utf-8")
print("Version set to 0.14.7 (30)")
