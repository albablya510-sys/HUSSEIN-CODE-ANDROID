from pathlib import Path

ROOT = Path("hcl92/rev6work")
MAIN = ROOT / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
GRADLE = ROOT / "app/build.gradle"

source = MAIN.read_text(encoding="utf-8")
old = """            setTextIsSelectable(true)"""
if old not in source:
    raise SystemExit("Expected selectable output TextView line not found; refusing unsafe edit")
source = source.replace(old, """            // Keep output text non-selectable so the parent ScrollView receives vertical drag gestures.
            setTextIsSelectable(false)
            isLongClickable = false""", 1)

old_scroll = """        val outputScroll = ScrollView(this).apply {
            addView(outputView)
        }"""
new_scroll = """        val outputScroll = ScrollView(this).apply {
            isFillViewport = false
            isSmoothScrollingEnabled = true
            isVerticalScrollBarEnabled = true
            overScrollMode = View.OVER_SCROLL_IF_CONTENT_SCROLLS
            addView(outputView, ScrollView.LayoutParams(
                ScrollView.LayoutParams.MATCH_PARENT,
                ScrollView.LayoutParams.WRAP_CONTENT
            ))
            setOnTouchListener { view, event ->
                when (event.actionMasked) {
                    android.view.MotionEvent.ACTION_DOWN,
                    android.view.MotionEvent.ACTION_MOVE ->
                        view.parent?.requestDisallowInterceptTouchEvent(true)
                    android.view.MotionEvent.ACTION_UP,
                    android.view.MotionEvent.ACTION_CANCEL ->
                        view.parent?.requestDisallowInterceptTouchEvent(false)
                }
                false
            }
        }"""
if old_scroll in source:
    source = source.replace(old_scroll, new_scroll, 1)
elif "isSmoothScrollingEnabled = true" not in source:
    raise SystemExit("Expected outputScroll block not found; refusing unsafe edit")

MAIN.write_text(source, encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")
if "versionName '0.10.5'" in gradle:
    gradle = gradle.replace("versionName '0.10.5'", "versionName '0.10.6'", 1)
elif "versionName '0.10.6'" not in gradle:
    raise SystemExit("Could not safely identify current app version")
GRADLE.write_text(gradle, encoding="utf-8")
print("0.10.6: disabled selectable output text and configured ScrollView child/layout for vertical scrolling")
