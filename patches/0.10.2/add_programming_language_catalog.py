from pathlib import Path

ROOT = Path("hcl92/rev6work")
MAIN = ROOT / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
GRADLE = ROOT / "app/build.gradle"

source = MAIN.read_text(encoding="utf-8")

old_label = 'text = t("لغة البرمجة", "Programming language")'
new_label = 'text = t("اختيار لغة البرمجة", "Choose programming language")'
if source.count(old_label) != 1:
    raise SystemExit("Could not uniquely locate programming-language label")
source = source.replace(old_label, new_label, 1)

old_list = '''        val languages = if (english) listOf("HCL — Hussein Code", "Python (Preview)", "HTML / CSS / JavaScript") else listOf("HCL — لغة حسين", "Python (تجريبي)", "HTML / CSS / JavaScript")
        languageSpinner.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, languages)
'''
new_list = '''        // Broad catalog of established programming and web languages.
        // HCL, Python and the HTML/CSS/JavaScript web runtime are currently executable.
        val languages = if (english) listOf(
            "HCL — Hussein Code", "Python", "HTML / CSS / JavaScript",
            "C", "C++", "C#", "Java", "Kotlin", "Swift", "Objective-C",
            "JavaScript", "TypeScript", "Dart", "Go", "Rust", "PHP",
            "Ruby", "Perl", "Lua", "R", "MATLAB", "Julia", "Scala",
            "Groovy", "Clojure", "F#", "Visual Basic .NET", "Delphi / Object Pascal",
            "Assembly", "Fortran", "COBOL", "Ada", "Pascal", "Bash / Shell",
            "PowerShell", "SQL", "PL/SQL", "T-SQL", "HTML", "CSS",
            "SCSS / Sass", "Less", "XML", "JSON", "YAML", "GraphQL",
            "Haskell", "Erlang", "Elixir", "OCaml", "Reason", "Scheme",
            "Common Lisp", "Prolog", "Smalltalk", "D", "Zig", "Nim",
            "Crystal", "V", "Solidity", "Vyper", "Apex", "ABAP",
            "Scratch", "Logo", "Q#"
        ) else listOf(
            "HCL — لغة حسين", "Python", "HTML / CSS / JavaScript",
            "C", "C++", "C#", "Java", "Kotlin", "Swift", "Objective-C",
            "JavaScript", "TypeScript", "Dart", "Go", "Rust", "PHP",
            "Ruby", "Perl", "Lua", "R", "MATLAB", "Julia", "Scala",
            "Groovy", "Clojure", "F#", "Visual Basic .NET", "Delphi / Object Pascal",
            "Assembly", "Fortran", "COBOL", "Ada", "Pascal", "Bash / Shell",
            "PowerShell", "SQL", "PL/SQL", "T-SQL", "HTML", "CSS",
            "SCSS / Sass", "Less", "XML", "JSON", "YAML", "GraphQL",
            "Haskell", "Erlang", "Elixir", "OCaml", "Reason", "Scheme",
            "Common Lisp", "Prolog", "Smalltalk", "D", "Zig", "Nim",
            "Crystal", "V", "Solidity", "Vyper", "Apex", "ABAP",
            "Scratch", "Logo", "Q#"
        )
        languageSpinner.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, languages)
'''
if source.count(old_list) != 1:
    raise SystemExit("Could not uniquely locate existing language list")
source = source.replace(old_list, new_list, 1)

old_dispatch = '''        val selectedLanguage = languageSpinner.selectedItemPosition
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
'''
new_dispatch = '''        val selectedLanguage = languageSpinner.selectedItemPosition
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
        if (selectedLanguage == 10) {
            runJavaScriptSource(source)
            return
        }
        if (selectedLanguage > 2) {
            val selectedName = languageSpinner.selectedItem?.toString() ?: "Unknown"
            outputView.text = t(
                "تم اختيار لغة $selectedName. محرك التنفيذ الخاص بها لم يُدمج بعد.",
                "Selected $selectedName. Its execution engine has not been integrated yet."
            )
            return
        }
        val selectedEngine = engineSpinner.selectedItemPosition
'''
if source.count(old_dispatch) != 1:
    raise SystemExit("Could not uniquely locate language dispatch")
source = source.replace(old_dispatch, new_dispatch, 1)

if "private fun runJavaScriptSource(source: String)" not in source:
    method = r'''    private fun runJavaScriptSource(source: String) {
        val encoded = android.util.Base64.encodeToString(
            source.toByteArray(Charsets.UTF_8),
            android.util.Base64.NO_WRAP
        )
        val html = """
            <!DOCTYPE html>
            <html><head><meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <style>
              body { font-family: monospace; padding: 16px; background: #eef4fb; color: #18324b; }
              pre { white-space: pre-wrap; overflow-wrap: anywhere; background: white; padding: 16px; border-radius: 10px; }
              .error { color: #b42318; }
            </style></head><body>
            <h3>HUSSEIN CODE — JavaScript</h3><pre id="result"></pre>
            <script>
              const output = document.getElementById('result');
              const write = (kind, args) => {
                const line = args.map(v => {
                  try { return typeof v === 'object' ? JSON.stringify(v) : String(v); }
                  catch (_) { return String(v); }
                }).join(' ');
                const row = document.createElement('div');
                if (kind === 'error') row.className = 'error';
                row.textContent = line;
                output.appendChild(row);
              };
              ['log','info','warn','error'].forEach(kind => {
                console[kind] = (...args) => write(kind, args);
              });
              window.onerror = (message, file, line, column) => {
                write('error', ['JavaScript error: ' + message + ' (' + line + ':' + column + ')']);
              };
              try {
                const code = atob('$encoded');
                (new Function(code))();
              } catch (error) {
                write('error', [error.name + ': ' + error.message]);
              }
            </script></body></html>
        """.trimIndent()
        showWebPreview(html)
        outputView.text = t(
            "تم تشغيل JavaScript داخل محرك الويب المدمج.",
            "JavaScript executed in the embedded web engine."
        )
    }

'''
    marker = "    private fun looksLikeWebProject(source: String): Boolean {"
    if source.count(marker) != 1:
        raise SystemExit("Could not locate method insertion point for JavaScript runtime")
    source = source.replace(marker, method + marker, 1)

MAIN.write_text(source, encoding="utf-8")

gradle = GRADLE.read_text(encoding="utf-8")
if "versionName '0.10.0'" in gradle:
    gradle = gradle.replace("versionName '0.10.0'", "versionName '0.10.3'", 1)
elif "versionName '0.10.1'" in gradle:
    gradle = gradle.replace("versionName '0.10.1'", "versionName '0.10.3'", 1)
elif "versionName '0.10.2'" in gradle:
    gradle = gradle.replace("versionName '0.10.2'", "versionName '0.10.3'", 1)
elif "versionName '0.10.3'" not in gradle:
    raise SystemExit("Could not safely identify current app version")
GRADLE.write_text(gradle, encoding="utf-8")

print("Added 65+ language choices, JavaScript WebView execution adapter, and version 0.10.3")
