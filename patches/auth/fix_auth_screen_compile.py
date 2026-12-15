from pathlib import Path

p = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
s = p.read_text(encoding="utf-8")

replacements = [
    ("val login = Button(this).apply {", "val loginButton = Button(this)\n        loginButton.apply {"),
    ("runOnUiThread {\n                            if (!Python.isStarted()) Python.start(AndroidPlatform(this))",
     "this@MainActivity.runOnUiThread {\n                            if (!Python.isStarted()) Python.start(AndroidPlatform(this@MainActivity))"),
    ("runOnUiThread {\n                            status.setTextColor(0xFFB3261E.toInt())",
     "this@MainActivity.runOnUiThread {\n                            status.setTextColor(0xFFB3261E.toInt())"),
    ("                            login.isEnabled = true", "                            loginButton.isEnabled = true"),
    ("root.addView(login, matchWrap().apply { topMargin = dp(8) })",
     "root.addView(loginButton, matchWrap().apply { topMargin = dp(8) })"),
]
for old, new in replacements:
    if old not in s:
        raise SystemExit(f"Auth compile-fix anchor not found: {old[:80]!r}")
    s = s.replace(old, new, 1)
p.write_text(s, encoding="utf-8")
print("Fixed Activity context and login button capture in auth screen")
