from pathlib import Path

ROOT = Path("hcl92/rev6work")
MAIN = ROOT / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
GRADLE = ROOT / "app/build.gradle"
PY_RUNNER = ROOT / "app/src/main/python/python_runner.py"
TEST = ROOT / "test_python_runtime.py"

source = MAIN.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label}; found {count}")
    source = source.replace(old, new, 1)

if "private lateinit var languageSpinner: Spinner" not in source:
    replace_once(
        "    private lateinit var engineSpinner: Spinner\n",
        "    private lateinit var engineSpinner: Spinner\n    private lateinit var languageSpinner: Spinner\n",
        "engine spinner declaration"
    )

if "Language / اللغة" not in source:
    replace_once(
        '        val engineLabel = TextView(this).apply {\n',
        '''        val languageLabel = TextView(this).apply {
            text = t("لغة البرمجة", "Programming language")
            textSize = 14f
            setTextColor(0xFF20364D.toInt())
        }
        root.addView(languageLabel, matchWrap())

        languageSpinner = Spinner(this)
        val languages = if (english) listOf("HCL — Hussein Code", "Python (Preview)", "HTML / CSS / JavaScript") else listOf("HCL — لغة حسين", "Python (تجريبي)", "HTML / CSS / JavaScript")
        languageSpinner.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, languages)
        root.addView(languageSpinner, matchWrap())

        val engineLabel = TextView(this).apply {
''',
        "language selector insertion"
    )

replace_once(
    '''        val selectedEngine = engineSpinner.selectedItemPosition
        if (selectedEngine == 2 || looksLikeWebProject(source)) {
            if (!looksLikeWebProject(source)) {
                outputView.text = t(
                    "محرك الويب يحتاج ملف HTML كامل يبدأ بـ <!DOCTYPE html> أو <html>.",
                    "The Web engine needs a complete HTML document beginning with <!DOCTYPE html> or <html>."
                )
                return
            }
            showWebPreview(source)
            return
        }
''',
    '''        val selectedLanguage = languageSpinner.selectedItemPosition
        if (selectedLanguage == 2 || (selectedLanguage == 0 && looksLikeWebProject(source))) {
            if (!looksLikeWebProject(source)) {
                outputView.text = t(
                    "اختر مشروع HTML كامل يبدأ بـ <!DOCTYPE html> أو <html>.",
                    "Select a complete HTML document beginning with <!DOCTYPE html> or <html>."
                )
                return
            }
            showWebPreview(source)
            return
        }
        if (selectedLanguage == 1) {
            runPythonSource(source)
            return
        }
        val selectedEngine = engineSpinner.selectedItemPosition
        if (selectedEngine == 2) {
            outputView.text = t("اختر لغة HTML لتشغيل مشروع الويب.", "Select HTML to run a web project.")
            return
        }
''',
    "language dispatch"
)

if "private fun runPythonSource(source: String)" not in source:
    replace_once(
        "    private fun looksLikeWebProject(source: String): Boolean {\n",
        '''    private fun runPythonSource(source: String) {
        runButton.isEnabled = false
        runButton.text = t("جارٍ تشغيل Python...", "Running Python...")
        outputView.text = t("يتم تشغيل كود Python محلياً على الجهاز...", "Running Python code locally on this device...")
        thread {
            val result = try {
                Python.getInstance().getModule("python_runner").callAttr("run_code", source).toString()
            } catch (e: Exception) {
                "Python runtime error: ${e.message ?: e.javaClass.simpleName}"
            }
            runOnUiThread {
                outputView.text = result
                runButton.isEnabled = true
                runButton.text = t("تشغيل البرنامج", "Run program")
            }
        }
    }

    private fun looksLikeWebProject(source: String): Boolean {
''',
        "Python execution method insertion"
    )

replace_once(
    '        paint(Regex("#.*"), 0xFF78909C.toInt())\n',
    '        paint(Regex("#.*"), 0xFF78909C.toInt())\n',
    "syntax highlighter anchor"
)

MAIN.write_text(source, encoding="utf-8")

runner = r'''"""On-device Python execution adapter for HUSSEIN CODE.

This runs real Python syntax using the app's embedded CPython runtime.
It is intended for code written and explicitly run by the device owner.
It is NOT a security sandbox: executed code has the app process permissions.
"""
import contextlib
import io
import traceback


def run_code(source):
    stdout = io.StringIO()
    stderr = io.StringIO()
    namespace = {"__name__": "__main__"}
    try:
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            compiled = compile(source, "<hussein-code-python>", "exec")
            exec(compiled, namespace, namespace)
    except BaseException:
        traceback.print_exc(file=stderr)
    output = stdout.getvalue()
    errors = stderr.getvalue()
    if errors:
        output += ("\n" if output else "") + errors
    return output if output else "(no output)"
'''
if PY_RUNNER.exists():
    if PY_RUNNER.read_text(encoding="utf-8") != runner:
        raise SystemExit("Refusing to overwrite existing python_runner.py")
else:
    PY_RUNNER.write_text(runner, encoding="utf-8")

tests = r'''import unittest
from python_runner import run_code


class PythonRuntimeTests(unittest.TestCase):
    def test_real_python_function_and_output(self):
        source = """def add(a, b):
    return a + b
print(add(10, 20))
"""
        self.assertEqual(run_code(source).strip(), "30")

    def test_python_loop_and_list(self):
        source = """values = [1, 2, 3, 4]
print(sum(x for x in values if x % 2 == 0))
"""
        self.assertEqual(run_code(source).strip(), "6")

    def test_python_syntax_error_is_reported(self):
        result = run_code("if True print('broken')")
        self.assertIn("SyntaxError", result)


if __name__ == "__main__":
    unittest.main()
'''
if TEST.exists():
    if TEST.read_text(encoding="utf-8") != tests:
        raise SystemExit("Refusing to overwrite existing test_python_runtime.py")
else:
    TEST.write_text(tests, encoding="utf-8")

gradle = GRADLE.read_text(encoding="utf-8")
if "versionName '0.9.7'" in gradle:
    GRADLE.write_text(gradle.replace("versionCode 6", "versionCode 7", 1).replace("versionName '0.9.7'", "versionName '0.10.0'", 1), encoding="utf-8")
elif "versionName '0.10.0'" not in gradle:
    raise SystemExit("Could not safely identify app version; expected 0.9.7 or 0.10.0")
print("Added language selector, embedded Python execution adapter, tests, and version 0.10.0")
