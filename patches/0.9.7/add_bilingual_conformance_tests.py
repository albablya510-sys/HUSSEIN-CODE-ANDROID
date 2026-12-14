from pathlib import Path

ROOT = Path("hcl92/rev6work")
TEST = ROOT / "test_bilingual_conformance.py"
GRADLE = ROOT / "app/build.gradle"

content = r'''import unittest

from hussein import Interpreter, lex
from hussein_vm import VirtualMachine, compile_bytecode


class BilingualConformanceTests(unittest.TestCase):
    """Equivalent Arabic and English source forms must behave identically."""

    PAIRS = [
        (
            'اطبع("ok")',
            'print("ok")',
        ),
        (
            'إذا صحيح:\n اطبع("yes")\nنهاية',
            'if true:\n print("yes")\nend',
        ),
        (
            'إذا خطأ:\n اطبع("no")\nوإلا:\n اطبع("yes")\nنهاية',
            'if false:\n print("no")\nelse:\n print("yes")\nend',
        ),
        (
            'س = 0\nطالما س < 2:\n اطبع(س)\n س = س + 1\nنهاية',
            's = 0\nwhile s < 2:\n print(s)\n s = s + 1\nend',
        ),
        (
            'لكل س في [1, 2]:\n اطبع(س)\nنهاية',
            'for s in [1, 2]:\n print(s)\nend',
        ),
        (
            'دالة مربع(س):\n أرجع س * س\nنهاية\nاطبع(مربع(4))',
            'function square(s):\n return s * s\nend\nprint(square(4))',
        ),
        (
            'اطبع(صحيح)\nاطبع(خطأ)\nاطبع(لاشيء)',
            'print(true)\nprint(false)\nprint(none)',
        ),
        (
            'اطبع(صحيح و ليس خطأ)\nاطبع(خطأ أو صحيح)',
            'print(true and not false)\nprint(false or true)',
        ),
        (
            'لكل س في [1, 2, 3]:\n إذا س == 2:\n  استمر\n نهاية\n اطبع(س)\nنهاية',
            'for s in [1, 2, 3]:\n if s == 2:\n  continue\n end\n print(s)\nend',
        ),
        (
            'لكل س في [1, 2, 3]:\n إذا س == 2:\n  اكسر\n نهاية\n اطبع(س)\nنهاية',
            'for s in [1, 2, 3]:\n if s == 2:\n  break\n end\n print(s)\nend',
        ),
    ]

    @staticmethod
    def run_interpreter(source):
        output = []
        Interpreter(output=lambda *items: output.append(" ".join(map(str, items)))).run(source)
        return output

    @staticmethod
    def run_vm(source):
        output = []
        VirtualMachine(output=lambda *items: output.append(" ".join(map(str, items)))).run(
            compile_bytecode(source)
        )
        return output

    def test_arabic_and_english_program_pairs_match_in_both_engines(self):
        for index, (arabic, english) in enumerate(self.PAIRS):
            with self.subTest(pair=index, engine="interpreter"):
                self.assertEqual(self.run_interpreter(arabic), self.run_interpreter(english))
            with self.subTest(pair=index, engine="vm"):
                self.assertEqual(self.run_vm(arabic), self.run_vm(english))
            with self.subTest(pair=index, engine="cross-engine"):
                self.assertEqual(self.run_interpreter(arabic), self.run_vm(english))

    def test_keyword_spellings_map_to_same_token_kinds(self):
        groups = [
            ("اطبع", "print"),
            ("إذا", "اذا", "if"),
            ("وإلا", "والا", "else"),
            ("طالما", "while"),
            ("لكل", "for"),
            ("في", "in"),
            ("دالة", "function", "def"),
            ("ارجع", "أرجع", "return"),
            ("نهاية", "end"),
            ("صحيح", "true"),
            ("خطأ", "خطا", "false"),
            ("و", "and"),
            ("أو", "او", "or"),
            ("ليس", "not"),
            ("اكسر", "كسر", "break"),
            ("استمر", "continue"),
            ("لاشيء", "none", "null"),
        ]
        for group in groups:
            with self.subTest(group=group):
                kinds = [lex(word)[0].kind for word in group]
                self.assertEqual(len(set(kinds)), 1, (group, kinds))


if __name__ == "__main__":
    unittest.main()
'''

if TEST.exists():
    existing = TEST.read_text(encoding="utf-8")
    if existing != content:
        raise SystemExit("Refusing to overwrite an existing bilingual conformance test")
else:
    TEST.write_text(content, encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")
if "versionName '0.9.6'" in gradle:
    GRADLE.write_text(gradle.replace("versionName '0.9.6'", "versionName '0.9.7'", 1), encoding="utf-8")
elif "versionName '0.9.7'" not in gradle:
    raise SystemExit("Could not safely identify the current app versionName")
print("Installed table-driven Arabic/English conformance tests and set app version to 0.9.7")
