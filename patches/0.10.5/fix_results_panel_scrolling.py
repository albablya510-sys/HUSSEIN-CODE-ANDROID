from pathlib import Path
import re

ROOT = Path("hcl92/rev6work")
MAIN = ROOT / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
GRADLE = ROOT / "app/build.gradle"

source = MAIN.read_text(encoding="utf-8")

# Locate the dedicated output TextView by its variable name. The results panel
# already has a bounded layout in the Android UI; enable internal scrolling
# rather than allowing the outer page ScrollView to consume its gestures.
pattern = re.compile(
    r'(?P<prefix>val\\s+(?P<name>(?:output|result|console|diagnostic)[A-Za-z0-9_]*)'
    r'\\s*=\\s*TextView\\(this\\)\\.apply\\s*\\{)'
)
match = pattern.search(source)
if not match:
    raise SystemExit(
        "Could not identify the dedicated results TextView; no source was changed. "
        "Expected a TextView variable named output*, result*, console*, or diagnostic*."
    )

block_start = match.end()
# Find the closing brace of this apply block by counting braces, while ignoring
# braces inside quoted strings and comments sufficiently for this simple Kotlin block.
depth = 1
i = block_start
in_string = False
escaped = False
while i < len(source) and depth:
    ch = source[i]
    if in_string:
        if escaped:
            escaped = False
        elif ch == "\\\\":
            escaped = True
        elif ch == '"':
            in_string = False
    else:
        if ch == '"':
            in_string = True
        elif ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
    i += 1
if depth != 0:
    raise SystemExit("Could not safely locate results TextView block end")

block = source[match.start():i]
if "ScrollingMovementMethod" not in block:
    block = block[:-1] + """
            movementMethod = android.text.method.ScrollingMovementMethod.getInstance()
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
        }"""
    source = source[:match.start()] + block + source[i:]

MAIN.write_text(source, encoding="utf-8")

gradle = GRADLE.read_text(encoding="utf-8")
if "versionName '0.10.4'" in gradle:
    gradle = gradle.replace("versionName '0.10.4'", "versionName '0.10.5'", 1)
elif "versionName '0.10.5'" not in gradle:
    raise SystemExit("Could not safely identify current app version")
GRADLE.write_text(gradle, encoding="utf-8")
print("Enabled independent vertical scrolling for the HUSSEIN CODE results panel; version 0.10.5")
