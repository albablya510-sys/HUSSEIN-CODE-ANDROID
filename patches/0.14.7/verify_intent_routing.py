from pathlib import Path
import sys
main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
gradle = Path("hcl92/rev6work/app/build.gradle")
src = main.read_text(encoding="utf-8")
g = gradle.read_text(encoding="utf-8")
checks = {
    "Natural language task classifier": "private fun isNaturalLanguageTaskRequest(source: String)" in src,
    "Image/video/app request vocabulary": all(x in src for x in ['"فيديو"', '"صورة"', '"تطبيق"']),
    "Code signatures stay in code runtime": "codeSignatures.any" in src,
    "Natural language routes to HUSSEIN AI": "showLiveHusseinAiChat(source)" in src,
    "Natural language routing precedes runtime dispatch": src.index("if (isNaturalLanguageTaskRequest(source))") < src.index("val selectedLanguage = languageSpinner.selectedItemPosition"),
    "Chat accepts initial task": "showLiveHusseinAiChat(initialPrompt: String? = null)" in src,
    "Detected task is submitted": "send.performClick()" in src,
    "Version code 30": "versionCode 30" in g,
    "Version name 0.14.7": "versionName '0.14.7'" in g,
    "Visible footer updated": "HUSSEIN CODE • 0.14.7" in src,
}
failed = []
for label, ok in checks.items():
    if ok: print("PASS:", label)
    else:
        print("FAIL:", label)
        failed.append(label)
print(f"Intent routing checks: {len(checks)-len(failed)} passed, {len(failed)} failed")
if failed: sys.exit(1)
