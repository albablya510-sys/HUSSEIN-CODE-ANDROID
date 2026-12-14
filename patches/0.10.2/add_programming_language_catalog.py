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
        if (selectedLanguage > 2) {
            val selectedName = languageSpinner.selectedItem?.toString() ?: "Unknown"
            outputView.text = t(
                "تم اختيار لغة $selectedName. هذه اللغة موجودة في القائمة، لكن محرك الترجمة/التشغيل الخاص بها لم يُدمج بعد. ستُفعّل عند إضافة مترجمها أو بيئة تشغيلها.",
                "Selected $selectedName. This language is listed, but its compiler/runtime is not integrated yet. It will be enabled when its toolchain is added."
            )
            return
        }
        val selectedEngine = engineSpinner.selectedItemPosition
'''
if source.count(old_dispatch) != 1:
    raise SystemExit("Could not uniquely locate language dispatch")
source = source.replace(old_dispatch, new_dispatch, 1)

MAIN.write_text(source, encoding="utf-8")

gradle = GRADLE.read_text(encoding="utf-8")
if "versionName '0.10.0'" in gradle:
    gradle = gradle.replace("versionName '0.10.0'", "versionName '0.10.2'", 1)
elif "versionName '0.10.1'" in gradle:
    gradle = gradle.replace("versionName '0.10.1'", "versionName '0.10.2'", 1)
elif "versionName '0.10.2'" not in gradle:
    raise SystemExit("Could not safely identify current app version")
GRADLE.write_text(gradle, encoding="utf-8")

print("Added 65+ language choices, explicit choose-language label, safe unsupported-toolchain message, and version 0.10.2")
