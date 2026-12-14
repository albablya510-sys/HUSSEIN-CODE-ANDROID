from pathlib import Path

ROOT = Path("hcl92/rev6work")
MAIN = ROOT / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
RUNNER = ROOT / "app/src/main/python/python_runner.py"
GRADLE = ROOT / "app/build.gradle"

# Pass Android's private, writable workspace into the embedded Python runtime.
source = MAIN.read_text(encoding="utf-8")
if "import java.io.File" not in source:
    package_line = next((line for line in source.splitlines() if line.startswith("package ")), None)
    if package_line is None:
        raise SystemExit("Could not locate Kotlin package declaration for File import")
    source = source.replace(package_line, package_line + "\\n\\nimport java.io.File", 1)
old_call = 'Python.getInstance().getModule("python_runner").callAttr("run_code", source).toString()'
new_call = 'Python.getInstance().getModule("python_runner").callAttr("run_code", source, File(filesDir, "python_workspace").absolutePath).toString()'
if source.count(old_call) != 1:
    raise SystemExit("Could not uniquely locate Python run_code call; refusing unsafe edit")
source = source.replace(old_call, new_call, 1)
MAIN.write_text(source, encoding="utf-8")

runner = RUNNER.read_text(encoding="utf-8")
old_header = 'import contextlib\nimport io\nimport traceback\n\n\ndef run_code(source):'
new_header = '''import contextlib
import io
import os
import traceback


def run_code(source, workspace=None):'''
if runner.count(old_header) != 1:
    raise SystemExit("Unexpected python_runner.py structure; refusing unsafe edit")
runner = runner.replace(old_header, new_header, 1)

old_body = '''    namespace = {"__name__": "__main__"}
    try:
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            compiled = compile(source, "<hussein-code-python>", "exec")
            exec(compiled, namespace, namespace)
    except BaseException:
        traceback.print_exc(file=stderr)
    output = stdout.getvalue()
'''
new_body = '''    namespace = {"__name__": "__main__"}
    previous_cwd = os.getcwd()
    try:
        if workspace:
            os.makedirs(workspace, exist_ok=True)
            os.chdir(workspace)
            namespace["HUSSEIN_WORKSPACE"] = workspace
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            compiled = compile(source, "<hussein-code-python>", "exec")
            exec(compiled, namespace, namespace)
    except BaseException:
        traceback.print_exc(file=stderr)
    finally:
        try:
            os.chdir(previous_cwd)
        except OSError:
            pass
    output = stdout.getvalue()
'''
if runner.count(old_body) != 1:
    raise SystemExit("Unexpected Python execution body; refusing unsafe edit")
runner = runner.replace(old_body, new_body, 1)
RUNNER.write_text(runner, encoding="utf-8")

workspace_test = ROOT / "test_python_workspace.py"
workspace_test.write_text("""import tempfile
import unittest
from pathlib import Path
from python_runner import run_code


class PythonWorkspaceTests(unittest.TestCase):
    def test_writable_workspace_file_round_trip(self):
        with tempfile.TemporaryDirectory() as workspace:
            result = run_code(
                "from pathlib import Path\\np = Path('hussein_test.txt')\\np.write_text('HUSSEIN CODE', encoding='utf-8')\\nprint(p.read_text(encoding='utf-8'))",
                workspace
            )
            self.assertEqual(result.strip(), "HUSSEIN CODE")
            self.assertEqual((Path(workspace) / "hussein_test.txt").read_text(encoding="utf-8"), "HUSSEIN CODE")


if __name__ == "__main__":
    unittest.main()
""", encoding="utf-8")

gradle = GRADLE.read_text(encoding="utf-8")
if "versionName '0.10.6'" in gradle:
    gradle = gradle.replace("versionName '0.10.6'", "versionName '0.10.7'", 1)
elif "versionName '0.10.7'" not in gradle:
    raise SystemExit("Could not safely identify current app version")
GRADLE.write_text(gradle, encoding="utf-8")
print("Applied Python writable workspace fix and version 0.10.7")
