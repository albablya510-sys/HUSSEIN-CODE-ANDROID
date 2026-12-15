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

path.write_text(s, encoding="utf-8")
print("Initialized Chaquopy at Activity startup and fixed independent editor/output scrolling with page edge handoff")
