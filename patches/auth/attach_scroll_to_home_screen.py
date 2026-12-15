from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
source = main.read_text(encoding="utf-8")

old = """        root.addView(footer, matchWrap())

        setContentView(root)
    }

    private fun executeSource() {"""
new = """        root.addView(footer, matchWrap())

        // Attach scrolling to the IDE home screen itself (not the login screen).
        val homeScroll = ScrollView(this).apply {
            isFillViewport = true
            isVerticalScrollBarEnabled = true
            overScrollMode = View.OVER_SCROLL_IF_CONTENT_SCROLLS
            clipToPadding = false
            setPadding(0, 0, 0, dp(12))
            addView(root, android.widget.FrameLayout.LayoutParams(
                android.widget.FrameLayout.LayoutParams.MATCH_PARENT,
                android.widget.FrameLayout.LayoutParams.WRAP_CONTENT
            ))
        }
        setContentView(homeScroll)
    }

    private fun executeSource() {"""

if source.count(old) != 1:
    raise SystemExit(f"Could not uniquely locate buildUi footer and content view: {source.count(old)}")
source = source.replace(old, new, 1)
main.write_text(source, encoding="utf-8")
print("Attached the vertical ScrollView to buildUi home screen")
