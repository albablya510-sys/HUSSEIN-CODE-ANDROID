from pathlib import Path
gradle = Path("hcl92/rev6work/app/build.gradle")
src = gradle.read_text(encoding="utf-8")
if "versionCode 21" not in src or "versionName '0.12.4'" not in src:
    raise SystemExit("Expected version 0.12.4 was not found")
src = src.replace("versionCode 21", "versionCode 22", 1)
src = src.replace("versionName '0.12.4'", "versionName '0.13.0'", 1)
gradle.write_text(src, encoding="utf-8")
print("Version set to 0.13.0")
