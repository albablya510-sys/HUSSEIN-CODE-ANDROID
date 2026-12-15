from pathlib import Path

p = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one anchor, found {n}")
    s = s.replace(old, new, 1)

once(
'''    private var accessToken: String? = null
    private var signedInUid: String? = null
    private var primaryOwner = false
''',
'''    private var accessToken: String? = null
    private var refreshToken: String? = null
    private var signedInUid: String? = null
    private var primaryOwner = false

    private val sessionPrefs by lazy {
        getSharedPreferences("hussein_code_auth", MODE_PRIVATE)
    }
''',
"session fields")

once(
'''        english = getPreferences(MODE_PRIVATE).getBoolean("english_ui", false)
        showLoginUi()
    }
''',
'''        english = getPreferences(MODE_PRIVATE).getBoolean("english_ui", false)
        restoreSessionOrShowLogin()
    }

    private fun showRestoringSessionUi() {
        val page = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(dp(24), dp(24), dp(24), dp(24))
            setBackgroundColor(0xFFF4F7FB.toInt())
        }
        page.addView(TextView(this).apply {
            text = "HUSSEIN CODE"
            textSize = 26f
            typeface = Typeface.DEFAULT_BOLD
            gravity = Gravity.CENTER
            setTextColor(0xFF10243A.toInt())
        }, matchWrap())
        page.addView(TextView(this).apply {
            text = t("جارٍ استعادة جلسة الدخول...", "Restoring your session...")
            textSize = 15f
            gravity = Gravity.CENTER
            setTextColor(0xFF526579.toInt())
            setPadding(0, dp(14), 0, 0)
        }, matchWrap())
        setContentView(page)
    }

    private fun restoreSessionOrShowLogin() {
        val savedRefresh = sessionPrefs.getString("refresh_token", null)
        if (savedRefresh.isNullOrBlank()) {
            showLoginUi()
            return
        }
        showRestoringSessionUi()
        thread {
            try {
                val result = requestJson(
                    "/auth/v1/token?grant_type=refresh_token",
                    "POST",
                    JSONObject().put("refresh_token", savedRefresh),
                    null
                )
                acceptSession(result, expectedOwner = null)
                runOnUiThread { buildUi() }
            } catch (_: Exception) {
                clearSavedSession()
                runOnUiThread { showLoginUi() }
            }
        }
    }

    private fun acceptSession(result: JSONObject, expectedOwner: Boolean?) {
        val user = result.optJSONObject("user") ?: throw Exception("Invalid session response")
        val uid = user.optString("id")
        val isOwner = uid == primaryOwnerUid
        if (expectedOwner == true && !isOwner) throw Exception("هذا البريد ليس حساب المالك الأساسي")
        if (expectedOwner == false && isOwner) throw Exception("استخدم دخول المالك بالبريد الإلكتروني")
        val access = result.optString("access_token")
        val refresh = result.optString("refresh_token")
        if (access.isBlank() || refresh.isBlank()) throw Exception("Session tokens missing")
        accessToken = access
        refreshToken = refresh
        signedInUid = uid
        primaryOwner = isOwner
        sessionPrefs.edit()
            .putString("refresh_token", refresh)
            .putString("user_id", uid)
            .apply()
    }

    private fun clearSavedSession() {
        accessToken = null
        refreshToken = null
        signedInUid = null
        primaryOwner = false
        sessionPrefs.edit().clear().apply()
    }
''',
"session restoration functions")

once(
'''                        val user = result.optJSONObject("user") ?: throw Exception("Invalid sign-in response")
                        val uid = user.optString("id")
                        if (ownerLogin && uid != primaryOwnerUid) throw Exception("هذا البريد ليس حساب المالك الأساسي")
                        if (!ownerLogin && uid == primaryOwnerUid) throw Exception("استخدم دخول المالك بالبريد الإلكتروني")
                        accessToken = result.optString("access_token")
                        signedInUid = uid
                        primaryOwner = uid == primaryOwnerUid
                        runOnUiThread {
                            if (!Python.isStarted()) Python.start(AndroidPlatform(this))
                            buildUi()
                        }
''',
'''                        acceptSession(result, expectedOwner = ownerLogin)
                        runOnUiThread {
                            if (!Python.isStarted()) Python.start(AndroidPlatform(this@MainActivity))
                            buildUi()
                        }
''',
"login session acceptance")

once(
'''    private fun signOut() {
        accessToken = null
        signedInUid = null
        primaryOwner = false
        showLoginUi()
    }
''',
'''    private fun signOut() {
        clearSavedSession()
        showLoginUi()
    }
''',
"sign out clear")

once(
'''        root.addView(sourceEditor, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f
        ))
''',
'''        root.addView(sourceEditor, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, dp(320)
        ))
''',
"editor fixed height for scroll page")

once(
'''        val outputScroll = ScrollView(this).apply {
            addView(outputView)
        }
        root.addView(outputScroll, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, dp(145)
        ))
''',
'''        root.addView(outputView, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, dp(145)
        ))
''',
"output inner scroll removal")

once(
'''        setContentView(root)
    }

    private fun executeSource() {
''',
'''        val pageScroll = ScrollView(this).apply {
            isFillViewport = true
            clipToPadding = false
            overScrollMode = View.OVER_SCROLL_IF_CONTENT_SCROLLS
        }
        pageScroll.addView(root, ScrollView.LayoutParams(
            ScrollView.LayoutParams.MATCH_PARENT,
            ScrollView.LayoutParams.WRAP_CONTENT
        ))
        setContentView(pageScroll)
    }

    private fun executeSource() {
''',
"home screen outer scroll container")

p.write_text(s, encoding="utf-8")
print("Added full-page scrolling and persisted Supabase refresh-token session restoration")
