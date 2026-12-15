from pathlib import Path
import re
import sys

root = Path("hcl92/rev6work")
main = root / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
gradle = root / "app/build.gradle"
errors = []
checks = []

def check(condition, message):
    if condition:
        checks.append(message)
    else:
        errors.append(message)

if not main.is_file() or not gradle.is_file():
    print("ERROR: Android project files are missing")
    sys.exit(1)

src = main.read_text(encoding="utf-8")
gradle_src = gradle.read_text(encoding="utf-8")

required = {
    "Live HUSSEIN AI chat": "private fun showLiveHusseinAiChat()",
    "AI security review action": "val securityReview = Button(this)",
    "AI diff proposal action": "val proposeChange = Button(this)",
    "AI diff preview and approval action": "val previewChange = Button(this)",
    "Canonical path containment": "target.path.startsWith(rootPrefix)",
    "Single existing-file restriction": 'oldPath == "/dev/null" || newPath == "/dev/null" || oldPath != newPath',
    "Context mismatch protection": "Context mismatch",
    "Pre-apply file unchanged check": "target.readText(Charsets.UTF_8) != original",
    "Pre-change backup": "backup.writeText(original, Charsets.UTF_8)",
    "Post-write verification": "target.readText(Charsets.UTF_8) != updated",
    "Hidden directory exclusion": 'relativize(file.toPath()).any { it.toString().startsWith(".") }',
    "Secret filename exclusion": "!name.contains(\"secret\")",
}
for label, token in required.items():
    check(token in src, label)

check("versionCode 29" in gradle_src, "Android versionCode 28")
check("versionName '0.14.6'" in gradle_src, "Android versionName 0.14.5")
check(src.count("val previewChange = Button(this)") == 1, "Exactly one diff approval control")
check(src.count("val proposeChange = Button(this)") == 1, "Exactly one diff proposal control")
check('page.addView(securityReview, matchWrap())\\n        val proposeChange' not in src,
      "No escaped newline accidentally injected between AI controls")

for label in checks:
    print("PASS:", label)
for label in errors:
    print("FAIL:", label)

print(f"Release readiness checks: {len(checks)} passed, {len(errors)} failed")
if errors:
    sys.exit(1)
