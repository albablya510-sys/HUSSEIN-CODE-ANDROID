from pathlib import Path
gradle = Path("hcl92/rev6work/app/build.gradle")
src = gradle.read_text(encoding="utf-8")
if "versionCode 12" not in src or "versionName '0.11.5'" not in src:
    raise SystemExit("Expected version 0.11.5 was not found")
src = src.replace("versionCode 12", "versionCode 13", 1)
src = src.replace("versionName '0.11.5'", "versionName '0.11.6'", 1)
gradle.write_text(src, encoding="utf-8")
print("Version set to 0.11.6")
