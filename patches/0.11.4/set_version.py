from pathlib import Path
gradle = Path("hcl92/rev6work/app/build.gradle")
src = gradle.read_text(encoding="utf-8")
if "versionCode 10" not in src or "versionName '0.11.2'" not in src:
    raise SystemExit("Expected version 0.11.2 was not found")
src = src.replace("versionCode 10", "versionCode 11", 1)
src = src.replace("versionName '0.11.2'", "versionName '0.11.4'", 1)
gradle.write_text(src, encoding="utf-8")
print("Version set to 0.11.4")
