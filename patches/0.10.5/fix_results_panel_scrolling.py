from pathlib import Path

ROOT = Path("hcl92/rev6work")
MAIN = ROOT / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
GRADLE = ROOT / "app/build.gradle"

source = MAIN.read_text(encoding="utf-8")
old = """        val outputScroll = ScrollView(this).apply {
            addView(outputView)
        }"""
new = """        val outputScroll = ScrollView(this).apply {
            isFillViewport = false
            isVerticalScrollBarEnabled = true
            overScrollMode = View.OVER_SCROLL_IF_CONTENT_SCROLLS
            addView(outputView)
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
if old not in source:
    raise SystemExit("Expected outputScroll block not found; refusing unsafe edit")
source = source.replace(old, new, 1)
MAIN.write_text(source, encoding="utf-8")

gradle = GRADLE.read_text(encoding="utf-8")
if "versionName '0.10.4'" in gradle:
    gradle = gradle.replace("versionName '0.10.4'", "versionName '0.10.5'", 1)
elif "versionName '0.10.5'" not in gradle:
    raise SystemExit("Could not safely identify current app version")
GRADLE.write_text(gradle, encoding="utf-8")
print("Enabled nested vertical scrolling and gesture handoff for outputScroll; version 0.10.5")
