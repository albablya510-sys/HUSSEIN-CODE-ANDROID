from pathlib import Path

target = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
source = target.read_text(encoding="utf-8")

old_editor = """            minLines = 9
            setText(initialSource ?: exampleProgram())"""
new_editor = """            minLines = 9
            setHorizontallyScrolling(true)
            isVerticalScrollBarEnabled = true
            overScrollMode = View.OVER_SCROLL_IF_CONTENT_SCROLLS
            inputType = android.text.InputType.TYPE_CLASS_TEXT or
                android.text.InputType.TYPE_TEXT_FLAG_MULTI_LINE or
                android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS
            setText(initialSource ?: exampleProgram())"""

old_height = """        root.addView(sourceEditor, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f
        ))"""
new_height = """        // Keep the code editor visible on compact screens and while the keyboard is open.
        root.addView(sourceEditor, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, dp(240)
        ))"""

old_content = """        setContentView(root)"""
new_content = """        // Scroll the complete IDE page on short screens; the editor has its own scroll area.
        val pageScroll = ScrollView(this).apply {
            isFillViewport = true
            clipToPadding = false
            setPadding(0, 0, 0, dp(8))
            addView(root, android.widget.FrameLayout.LayoutParams(
                android.widget.FrameLayout.LayoutParams.MATCH_PARENT,
                android.widget.FrameLayout.LayoutParams.WRAP_CONTENT
            ))
        }
        setContentView(pageScroll)"""

for old, new, label in [
    (old_editor, new_editor, "editor input configuration"),
    (old_height, new_height, "editor fixed height"),
    (old_content, new_content, "page scrolling container"),
]:
    if old not in source:
        raise SystemExit(f"Expected source section not found: {label}")
    source = source.replace(old, new, 1)

target.write_text(source, encoding="utf-8")
print("Applied HUSSEIN CODE 0.10.1 editor layout fix")
