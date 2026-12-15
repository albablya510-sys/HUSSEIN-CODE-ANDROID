from pathlib import Path
gradle = Path("hcl92/rev6work/app/build.gradle")
src = gradle.read_text(encoding="utf-8")
if "versionCode 14" not in src or "versionName '0.11.7'" not in src:
    raise SystemExit("Expected version 0.11.7 was not found")
src = src.replace("versionCode 14", "versionCode 15", 1)
src = src.replace("versionName '0.11.7'", "versionName '0.11.8'", 1)
gradle.write_text(src, encoding="utf-8")
print("Version set to 0.11.8")
