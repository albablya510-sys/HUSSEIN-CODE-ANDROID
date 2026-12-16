from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")
old_sig = "    private fun showLiveHusseinAiChat() {"
new_sig = "    private fun showLiveHusseinAiChat(initialPrompt: String? = null) {"
if src.count(old_sig) != 1:
    raise SystemExit("Live AI chat method signature not found exactly once")
src = src.replace(old_sig, new_sig, 1)

old_dialog = "        dialog.show()"
new_dialog = """        dialog.show()
        if (!initialPrompt.isNullOrBlank()) {
            input.setText(initialPrompt)
            input.setSelection(input.text.length)
            input.postDelayed({ if (dialog.isShowing && send.isEnabled) send.performClick() }, 250)
        }"""
method_start = src.index(new_sig)
method_end = src.find("\\n    private fun ", method_start + len(new_sig))
if method_end < 0:
    method_end = len(src)
method_body = src[method_start:method_end]
if method_body.count(old_dialog) != 1:
    raise SystemExit("Expected one dialog.show() call inside live chat method")
method_body = method_body.replace(old_dialog, new_dialog, 1)
src = src[:method_start] + method_body + src[method_end:]

anchor = "    private fun executeSource() {"
method = r'''    private fun isNaturalLanguageTaskRequest(source: String): Boolean {
        val value = source.trim()
        if (value.isEmpty()) return false
        val lower = value.lowercase(java.util.Locale.ROOT)
        val codeSignatures = listOf(
            Regex("(?m)^\\s*(def |class |import |from |print\\s*\\(|if .+:|for .+ in .+:|while .+:|fun |package |#include|public static void main)"),
            Regex("(?m)^\\s*(val |var |const |let |function |return |console\\.)"),
            Regex("(?m)^\\s*[{}\\[\\];]+\\s*$")
        )
        if (codeSignatures.any { it.containsMatchIn(value) }) return false
        val taskTerms = listOf(
            "صمم", "صمملي", "انشئ", "أنشئ", "سوي", "سوّي", "اعمل", "اعملي",
            "اريد صورة", "أريد صورة", "صورة", "صوره", "فيديو", "فديو", "اعلان", "إعلان",
            "تطبيق", "برنامج", "موقع", "شعار", "بوستر", "تصميم", "مونتاج",
            "create", "make me", "build me", "generate", "design", "create an image",
            "make a video", "video ad", "advertisement", "mobile app", "website", "logo"
        )
        val hasTaskTerm = taskTerms.any { lower.contains(it.lowercase(java.util.Locale.ROOT)) }
        val looksLikeCode = value.contains("\\n") && (
            lower.contains("def ") || lower.contains("import ") ||
            lower.contains("class ") || lower.contains("fun ") ||
            lower.contains("console.log") || lower.contains("print(")
        )
        return hasTaskTerm && !looksLikeCode
    }

'''
if src.count(anchor) != 1:
    raise SystemExit("executeSource insertion point not found exactly once")
src = src.replace(anchor, method + anchor, 1)

old_source = """        val selectedLanguage = languageSpinner.selectedItemPosition
        if (selectedLanguage == 2 || (selectedLanguage == 0 && looksLikeWebProject(source))) {"""
new_source = """        if (isNaturalLanguageTaskRequest(source)) {
            outputView.text = t(
                "تم التعرف على طلب طبيعي. جارٍ تحويله إلى HUSSEIN AI بدلاً من تشغيله ككود.",
                "Natural-language task detected. Routing it to HUSSEIN AI instead of executing it as code."
            )
            showLiveHusseinAiChat(source)
            return
        }
        val selectedLanguage = languageSpinner.selectedItemPosition
        if (selectedLanguage == 2 || (selectedLanguage == 0 && looksLikeWebProject(source))) {"""
if src.count(old_source) != 1:
    raise SystemExit("executeSource language dispatch anchor not found exactly once")
src = src.replace(old_source, new_source, 1)
main.write_text(src, encoding="utf-8")
print("Added natural-language task routing from editor to HUSSEIN AI")
