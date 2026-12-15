from pathlib import Path

path = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
source = path.read_text(encoding="utf-8")

editor_anchor = """            setText(initialSource ?: exampleProgram())"""
editor_listener = """            setText(initialSource ?: exampleProgram())
            // Nested scrolling: keep gestures inside the editor while it can scroll,
            // then hand the gesture to the whole-page ScrollView at the editor edge.
            var editorLastY = 0f
            setOnTouchListener { view, event ->
                when (event.actionMasked) {
                    android.view.MotionEvent.ACTION_DOWN -> {
                        editorLastY = event.y
                        view.parent?.requestDisallowInterceptTouchEvent(true)
                    }
                    android.view.MotionEvent.ACTION_MOVE -> {
                        val deltaY = event.y - editorLastY
                        val direction = if (deltaY > 0f) -1 else 1
                        view.parent?.requestDisallowInterceptTouchEvent(
                            view.canScrollVertically(direction)
                        )
                        editorLastY = event.y
                    }
                    android.view.MotionEvent.ACTION_UP,
                    android.view.MotionEvent.ACTION_CANCEL ->
                        view.parent?.requestDisallowInterceptTouchEvent(false)
                }
                false
            }"""
if source.count(editor_anchor) != 1:
    raise SystemExit(f"Editor anchor expected once, found {source.count(editor_anchor)}")
source = source.replace(editor_anchor, editor_listener, 1)

old_output = """            setOnTouchListener { view, event ->
                when (event.actionMasked) {
                    android.view.MotionEvent.ACTION_DOWN,
                    android.view.MotionEvent.ACTION_MOVE ->
                        view.parent?.requestDisallowInterceptTouchEvent(true)
                    android.view.MotionEvent.ACTION_UP,
                    android.view.MotionEvent.ACTION_CANCEL ->
                        view.parent?.requestDisallowInterceptTouchEvent(false)
                }
                false
            }"""
new_output = """            // Scroll output internally, then hand off to the page at the top/bottom edge.
            var outputLastY = 0f
            setOnTouchListener { view, event ->
                when (event.actionMasked) {
                    android.view.MotionEvent.ACTION_DOWN -> {
                        outputLastY = event.y
                        view.parent?.requestDisallowInterceptTouchEvent(true)
                    }
                    android.view.MotionEvent.ACTION_MOVE -> {
                        val deltaY = event.y - outputLastY
                        val direction = if (deltaY > 0f) -1 else 1
                        view.parent?.requestDisallowInterceptTouchEvent(
                            view.canScrollVertically(direction)
                        )
                        outputLastY = event.y
                    }
                    android.view.MotionEvent.ACTION_UP,
                    android.view.MotionEvent.ACTION_CANCEL ->
                        view.parent?.requestDisallowInterceptTouchEvent(false)
                }
                false
            }"""
if source.count(old_output) != 1:
    raise SystemExit(f"Output scroll touch listener expected once, found {source.count(old_output)}")
source = source.replace(old_output, new_output, 1)

path.write_text(source, encoding="utf-8")
print("Enabled independent scrolling for code editor and output panel with edge handoff to the full page")
