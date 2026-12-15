from pathlib import Path
gradle = Path("hcl92/rev6work/app/build.gradle")
src = gradle.read_text(encoding="utf-8")
if "versionCode 17" not in src or "versionName '0.12.0'" not in src:
    raise SystemExit("Expected version 0.12.0 was not found")
src = src.replace("versionCode 17", "versionCode 18", 1)
src = src.replace("versionName '0.12.0'", "versionName '0.12.1'", 1)
gradle.write_text(src, encoding="utf-8")
print("Version set to 0.12.1")
