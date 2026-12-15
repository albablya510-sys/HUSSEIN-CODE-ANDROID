from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")

old_add = """        // Keep the code editor visible on compact screens and while the keyboard is open.
        root.addView(sourceEditor, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, dp(240)
        ))"""
new_add = """        // Professional editor row: synchronized line-number gutter + editable source.
        val lineNumberGutter = TextView(this).apply {
            text = "1"
            textSize = 13f
            typeface = Typeface.MONOSPACE
            gravity = Gravity.TOP or Gravity.END
            setTextColor(0xFF78909C.toInt())
            setBackgroundColor(0xFFF0F3F7.toInt())
            setPadding(dp(8), dp(12), dp(8), dp(12))
            includeFontPadding = false
        }
        val editorRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            setBackgroundColor(0xFFFFFFFF.toInt())
            addView(lineNumberGutter, LinearLayout.LayoutParams(dp(42), dp(240)))
            addView(sourceEditor, LinearLayout.LayoutParams(0, dp(240), 1f))
        }
        root.addView(editorRow, matchWrap())
        fun refreshLineNumbers() {
            val count = sourceEditor.lineCount.coerceAtLeast(1)
            lineNumberGutter.text = (1..count).joinToString("\\n")
        }
        sourceEditor.viewTreeObserver.addOnScrollChangedListener {
            lineNumberGutter.scrollTo(0, sourceEditor.scrollY)
        }
        refreshLineNumbers()"""
if src.count(old_add) != 1:
    raise SystemExit("Editor insertion anchor not found exactly once")
src = src.replace(old_add, new_add, 1)

old_watch = """            override fun afterTextChanged(s: Editable?) {
                if (!applyingHighlight && s != null) highlightCode(s)
            }"""
new_watch = """            override fun afterTextChanged(s: Editable?) {
                refreshLineNumbers()
                if (!applyingHighlight && s != null) highlightCode(s)
            }"""
if src.count(old_watch) != 1:
    raise SystemExit("TextWatcher anchor not found exactly once")
src = src.replace(old_watch, new_watch, 1)

key_anchor = """        sourceEditor.post { highlightCode(sourceEditor.text) }

        val editorActions"""
key_insert = """        sourceEditor.post { highlightCode(sourceEditor.text) }
        // Smart Enter indentation and paired delimiters for faster code authoring.
        sourceEditor.setOnKeyListener { _, keyCode, event ->
            if (event.action != android.view.KeyEvent.ACTION_DOWN) return@setOnKeyListener false
            val start = sourceEditor.selectionStart
            val end = sourceEditor.selectionEnd
            if (start < 0 || end < 0) return@setOnKeyListener false
            val editable = sourceEditor.text
            if (keyCode == android.view.KeyEvent.KEYCODE_ENTER) {
                val lineStart = editable.toString().lastIndexOf('\\n', (start - 1).coerceAtLeast(0)).let { it + 1 }
                val before = editable.substring(lineStart, start)
                val baseIndent = before.takeWhile { it == ' ' || it == '\\t' }
                val trimmed = before.trimEnd()
                val extraIndent = if (trimmed.endsWith(":") || trimmed.endsWith("{") || trimmed.endsWith("[") || trimmed.endsWith("(")) "    " else ""
                editable.replace(start, end, "\\n" + baseIndent + extraIndent)
                sourceEditor.setSelection(start + 1 + baseIndent.length + extraIndent.length)
                return@setOnKeyListener true
            }
            val typedChar = event.unicodeChar.toChar()
            val closing = when (typedChar) {
                '(' -> ')'
                '[' -> ']'
                '{' -> '}'
                '"' -> '"'
                '\\'' -> '\\''
                else -> null
            }
            if (closing != null) {
                editable.replace(start, end, "$typedChar$closing")
                sourceEditor.setSelection(start + 1)
                return@setOnKeyListener true
            }
            false
        }

        val editorActions"""
if src.count(key_anchor) != 1:
    raise SystemExit("Editor key handler insertion anchor not found")
src = src.replace(key_anchor, key_insert, 1)

# Update app-visible release label and broaden common language keywords.
src = src.replace("بيئة تطوير حسين كود 0.9.3", "بيئة تطوير حسين كود 0.13.0", 1)
src = src.replace("Hussein Code 0.9.3 development environment", "Hussein Code 0.13.0 development environment", 1)
src = src.replace("HUSSEIN CODE • 0.9.3", "HUSSEIN CODE • 0.13.0", 1)

old_keywords = """            paint(Regex("\\\\b(print|if|else|while|for|in|def|function|return|end|true|false|and|or|not|break|continue)\\\\b|اطبع|إذا|اذا|وإلا|والا|نهاية|end|دالة|ارجع|أرجع|لكل|في|طالما|اكسر|استمر"), 0xFF7B1FA2.toInt())"""
new_keywords = """            paint(Regex("\\\\b(print|if|elif|else|while|for|in|def|class|function|return|end|true|false|True|False|None|and|or|not|break|continue|import|from|as|try|except|finally|with|lambda|const|let|var|async|await|new|this|public|private|static|void|int|string|boolean|SELECT|FROM|WHERE|INSERT|INTO|VALUES|UPDATE|SET|DELETE|CREATE|TABLE|PRIMARY|KEY|JOIN|ON|ORDER|BY|GROUP|LIMIT|NULL|AND|OR)\\\\b|اطبع|إذا|اذا|وإلا|والا|نهاية|دالة|ارجع|أرجع|لكل|في|طالما|اكسر|استمر"), 0xFF7B1FA2.toInt())"""
if old_keywords in src:
    src = src.replace(old_keywords, new_keywords, 1)

main.write_text(src, encoding="utf-8")
print("Applied HUSSEIN CODE 0.13.0 professional editor enhancements")
