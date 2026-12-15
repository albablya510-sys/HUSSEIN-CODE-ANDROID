from pathlib import Path
gradle = Path("hcl92/rev6work/app/build.gradle")
src = gradle.read_text(encoding="utf-8")
src = src.replace("versionCode 22", "versionCode 23", 1)
src = src.replace("versionName '0.13.0'", "versionName '0.14.0'", 1)
gradle.write_text(src, encoding="utf-8")
print("Set HUSSEIN CODE version 0.14.0 (versionCode 23)")
