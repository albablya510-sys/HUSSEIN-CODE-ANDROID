from pathlib import Path

ROOT = Path("hcl92/rev6work")
MAIN = ROOT / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
GRADLE = ROOT / "app/build.gradle"

source = MAIN.read_text(encoding="utf-8")

# The editor is inside the page ScrollView. Keep vertical gestures in the
# EditText so long programs can be inspected without moving the whole page.
old = """            setHorizontallyScrolling(true)
            isVerticalScrollBarEnabled = true
            overScrollMode = View.OVER_SCROLL_IF_CONTENT_SCROLLS
"""
new = """            setHorizontallyScrolling(false)
            setSingleLine(false)
            gravity = android.view.Gravity.TOP or android.view.Gravity.START
            isVerticalScrollBarEnabled = true
            overScrollMode = View.OVER_SCROLL_IF_CONTENT_SCROLLS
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
"""
if old not in source:
    raise SystemExit("Expected editor scroll configuration not found; refusing unsafe edit")
source = source.replace(old, new, 1)
MAIN.write_text(source, encoding="utf-8")

gradle = GRADLE.read_text(encoding="utf-8")
if "versionName '0.10.3'" in gradle:
    gradle = gradle.replace("versionName '0.10.3'", "versionName '0.10.4'", 1)
elif "versionName '0.10.4'" not in gradle:
    raise SystemExit("Could not safely identify app version")
GRADLE.write_text(gradle, encoding="utf-8")
print("Applied HUSSEIN CODE 0.10.4 vertical editor scrolling fix")
