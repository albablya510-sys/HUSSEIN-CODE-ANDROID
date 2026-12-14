from pathlib import Path

ROOT = Path("hcl92/rev6work")
MAIN = ROOT / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
GRADLE = ROOT / "app/build.gradle"

s = MAIN.read_text(encoding="utf-8")

old = 'val engines = if (english) listOf("Interpreter", "Virtual machine (VM)") else listOf("المفسّر", "الآلة الافتراضية (VM)")'
new = 'val engines = if (english) listOf("Interpreter", "Virtual machine (VM)", "Web engine (HTML5)") else listOf("المفسّر", "الآلة الافتراضية (VM)", "محرك الويب (HTML5)")'
assert old in s, "engine list anchor not found"
s = s.replace(old, new, 1)

old = '''        root.addView(previewView, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, dp(300)
        ))
'''
new = '''        root.addView(previewView, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, dp(300)
        ))

        val webControls = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
        }
        val reloadWebButton = Button(this).apply {
            text = t("إعادة تشغيل الويب", "Reload web")
            isAllCaps = false
            setOnClickListener {
                if (previewView.visibility == View.VISIBLE) previewView.reload()
            }
        }
        val stopWebButton = Button(this).apply {
            text = t("إيقاف الويب", "Stop web")
            isAllCaps = false
            setOnClickListener {
                previewView.stopLoading()
                previewStatus.text = t("تم إيقاف المعاينة", "Preview stopped")
            }
        }
        webControls.addView(reloadWebButton, LinearLayout.LayoutParams(0, dp(42), 1f))
        webControls.addView(stopWebButton, LinearLayout.LayoutParams(0, dp(42), 1f))
        root.addView(webControls, matchWrap())
'''
assert old in s, "preview view anchor not found"
s = s.replace(old, new, 1)

old = '''        if (looksLikeWebProject(source)) {
            showWebPreview(source)
            return
        }
'''
new = '''        val selectedEngine = engineSpinner.selectedItemPosition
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
'''
assert old in s, "execute routing anchor not found"
s = s.replace(old, new, 1)

old = '''        return text.startsWith("<!doctype html") || text.startsWith("<html") ||
            (text.contains("<canvas") && (text.contains("<script") || text.contains("javascript")))
'''
new = '''        return text.startsWith("<!doctype html") || text.startsWith("<html") ||
            (text.contains("<canvas") && (text.contains("<script") || text.contains("javascript"))) ||
            (text.contains("<script") && text.contains("</script>") && text.contains("<body"))
'''
assert old in s, "web detection anchor not found"
s = s.replace(old, new, 1)

old = '''        previewView.loadDataWithBaseURL(
            "https://husseincode.local/", source, "text/html", "UTF-8", null
        )
'''
new = '''        previewView.stopLoading()
        previewView.loadDataWithBaseURL(
            "https://husseincode.local/", source, "text/html", "UTF-8", null
        )
'''
assert old in s, "web load anchor not found"
s = s.replace(old, new, 1)

MAIN.write_text(s, encoding="utf-8")
g = GRADLE.read_text(encoding="utf-8")
assert "versionName '0.9.3'" in g, "version anchor not found"
GRADLE.write_text(g.replace("versionName '0.9.3'", "versionName '0.9.4'", 1), encoding="utf-8")
print("Applied Web engine UI, preview controls, HTML routing and version 0.9.4")
