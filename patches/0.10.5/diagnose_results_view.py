from pathlib import Path
import re

p = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
s = p.read_text(encoding="utf-8")
for m in re.finditer(r'(?:val|var)\\s+([A-Za-z_][A-Za-z0-9_]*)\\s*=\\s*TextView\\(this\\)', s):
    start = max(0, m.start() - 220)
    end = min(len(s), m.end() + 900)
    print("\\n--- TEXTVIEW CANDIDATE:", m.group(1), "---\\n")
    print(s[start:end])
print("\\n--- ALL OUTPUT/RESULT REFERENCES ---")
for i, line in enumerate(s.splitlines(), 1):
    if re.search(r'output|result|console|diagnostic|نسخ|نتائج|أخطاء|خطأ', line, re.I):
        print(f"{i}: {line}")
