from pathlib import Path
import sys

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
gradle = Path("hcl92/rev6work/app/build.gradle")
src = main.read_text(encoding="utf-8")
g = gradle.read_text(encoding="utf-8")
checks = {
    "Project generator button exists": "مولّد مشروع بالوصف" in src,
    "Project type selection exists": "نوع المشروع" in src and "تطبيق أندرويد" in src,
    "Description input exists": "اكتب وصفك بالتفصيل" in src,
    "Arabic structured code-generation prompt": "اكتب محتوى كل ملف مطلوب بالكامل" in src,
    "English structured code-generation prompt": "Output every required source/configuration file in full" in src,
    "File paths are requested": "FILE: relative/path.ext" in src,
    "Image and video integration caveat": "لا تدّعِ إنشاء صورة أو فيديو فعلياً" in src,
    "Prompt submitted to live chat": "send.performClick()" in src,
    "Version code 31": "versionCode 31" in g,
    "Version name 0.15.0": "versionName '0.15.0'" in g,
    "Visible app version updated": "HUSSEIN CODE • 0.15.0" in src,
}
failed = []
for label, ok in checks.items():
    print(("PASS: " if ok else "FAIL: ") + label)
    if not ok: failed.append(label)
print(f"Project generator checks: {len(checks)-len(failed)} passed, {len(failed)} failed")
if failed: sys.exit(1)
