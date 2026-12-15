from pathlib import Path
gradle = Path("hcl92/rev6work/app/build.gradle")
src = gradle.read_text(encoding="utf-8")
if "versionCode 20" not in src or "versionName '0.12.3'" not in src:
    raise SystemExit("Expected version 0.12.3 was not found")
src = src.replace("versionCode 20", "versionCode 21", 1)
src = src.replace("versionName '0.12.3'", "versionName '0.12.4'", 1)
gradle.write_text(src, encoding="utf-8")
print("Version set to 0.12.4")
