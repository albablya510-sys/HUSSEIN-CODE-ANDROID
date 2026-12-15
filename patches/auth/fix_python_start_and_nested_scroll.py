from pathlib import Path

path = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
s = path.read_text(encoding="utf-8")

# Chaquopy must be started before any run request can execute Python code.
on_create = """    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = 0xFF10243A.toInt()"""
on_create_new = """    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (!Python.isStarted()) {
            Python.start(AndroidPlatform(applicationContext))
        }
        window.statusBarColor = 0xFF10243A.toInt()"""
if s.count(on_create) != 1:
    raise SystemExit(f"onCreate insertion point expected once, found {s.count(on_create)}")
s = s.replace(on_create, on_create_new, 1)

# Give the editor its own real vertical scroll and correctly pass gestures to the
# outer page only when the editor reaches its top or bottom.
editor_anchor = """            setText(initialSource ?: exampleProgram())"""
editor_new = """            setText(initialSource ?: exampleProgram())
            isVerticalScrollBarEnabled = true
            overScrollMode = View.OVER_SCROLL_IF_CONTENT_SCROLLS
            var editorLastY = 0f
            setOnTouchListener { view, event ->
                when (event.actionMasked) {
                    android.view.MotionEvent.ACTION_DOWN -> {
                        editorLastY = event.y
                        view.parent?.requestDisallowInterceptTouchEvent(true)
                    }
                    android.view.MotionEvent.ACTION_MOVE -> {
                        val dy = event.y - editorLastY
                        val direction = if (dy > 0f) -1 else 1
                        val editorCanContinue = view.canScrollVertically(direction)
                        view.parent?.requestDisallowInterceptTouchEvent(editorCanContinue)
                        editorLastY = event.y
                    }
                    android.view.MotionEvent.ACTION_UP,
                    android.view.MotionEvent.ACTION_CANCEL ->
                        view.parent?.requestDisallowInterceptTouchEvent(false)
                }
                false
            }"""
if s.count(editor_anchor) != 1:
    raise SystemExit(f"editor insertion point expected once, found {s.count(editor_anchor)}")
s = s.replace(editor_anchor, editor_new, 1)

# Replace the output listener installed by the preceding nested-scroll patch.
listener_old = """            // Scroll output internally, then hand off to the page at the top/bottom edge.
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
listener_new = """            var outputLastY = 0f
            setOnTouchListener { view, event ->
                when (event.actionMasked) {
                    android.view.MotionEvent.ACTION_DOWN -> {
                        outputLastY = event.y
                        view.parent?.requestDisallowInterceptTouchEvent(true)
                    }
                    android.view.MotionEvent.ACTION_MOVE -> {
                        val dy = event.y - outputLastY
                        val direction = if (dy > 0f) -1 else 1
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
if s.count(listener_old) != 1:
    raise SystemExit(f"previous output listener expected once, found {s.count(listener_old)}")
s = s.replace(listener_old, listener_new, 1)

path.write_text(s, encoding="utf-8")
print("Initialized Chaquopy at Activity startup and fixed independent editor/output scrolling with page edge handoff")
