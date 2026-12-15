from pathlib import Path
p = Path("hcl92/rev6work/app/build.gradle")
s = p.read_text(encoding="utf-8")
if "versionCode 24" not in s or "versionName '0.14.1'" not in s:
    raise SystemExit("Expected 0.14.1 version not found")
s = s.replace("versionCode 24", "versionCode 25", 1)
s = s.replace("versionName '0.14.1'", "versionName '0.14.2'", 1)
p.write_text(s, encoding="utf-8")
print("Version set to 0.14.2 (25)")
