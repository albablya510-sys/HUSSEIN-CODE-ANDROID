from pathlib import Path
import json

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")

if "private fun showLiveHusseinAiChat()" in src:
    raise SystemExit("Live HUSSEIN AI chat already added")

anchor = """        val openProjectButton = Button(this).apply {
"""
button = """        val liveChatButton = Button(this).apply {
            text = if (husseinAiEnglish) "Chat with HUSSEIN AI" else "محادثة مباشرة مع حسين AI"
            isAllCaps = false
            setOnClickListener { showLiveHusseinAiChat() }
        }
        content.addView(liveChatButton, android.widget.LinearLayout.LayoutParams(-1, -2).apply {
            topMargin = 8
            bottomMargin = 8
        })

"""
if src.count(anchor) != 1:
    raise SystemExit("Could not locate HUSSEIN AI workspace project button")
src = src.replace(anchor, button + anchor, 1)

marker = """    private fun showProjectDiscoveryForm(idea: String, parentDialog: android.app.Dialog) {
"""
methods = r'''    private fun showLiveHusseinAiChat() {
        if (accessToken.isNullOrBlank() || signedInUid.isNullOrBlank()) {
            android.widget.Toast.makeText(this, "يرجى تسجيل الدخول أولاً", android.widget.Toast.LENGTH_LONG).show()
            return
        }
        val prefs = getSharedPreferences("hussein_ai_chat_" + signedInUid, MODE_PRIVATE)
        val history = org.json.JSONArray(prefs.getString("messages", "[]") ?: "[]")
        val dialog = android.app.Dialog(this)
        val page = android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.VERTICAL
            setPadding(dp(16), dp(14), dp(16), dp(12))
            setBackgroundColor(0xFF0A111E.toInt())
        }
        val title = TextView(this).apply {
            text = "HUSSEIN AI"
            textSize = 23f
            typeface = Typeface.DEFAULT_BOLD
            setTextColor(0xFFFFFFFF.toInt())
        }
        page.addView(title, matchWrap())
        val subtitle = TextView(this).apply {
            text = if (husseinAiEnglish) "Live AI project engineer" else "مساعدك الذكي ومهندس مشاريعك"
            textSize = 12f
            setTextColor(0xFFB7C5DA.toInt())
        }
        page.addView(subtitle, matchWrap())
        val scroll = ScrollView(this)
        val transcript = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(0, dp(10), 0, dp(10))
        }
        fun addBubble(role: String, text: String) {
            val bubble = TextView(this).apply {
                this.text = (if (role == "assistant") "HUSSEIN AI\\n" else if (husseinAiEnglish) "You\\n" else "أنت\\n") + text
                textSize = 14f
                setTextColor(0xFFFFFFFF.toInt())
                setPadding(dp(12), dp(10), dp(12), dp(10))
                background = android.graphics.drawable.GradientDrawable().apply {
                    setColor(if (role == "assistant") 0xFF172A43.toInt() else 0xFF244B70.toInt())
                    cornerRadius = dp(14).toFloat()
                }
            }
            val params = LinearLayout.LayoutParams(-1, -2)
            params.setMargins(0, dp(4), 0, dp(4))
            transcript.addView(bubble, params)
        }
        for (i in 0 until history.length()) {
            val item = history.optJSONObject(i) ?: continue
            addBubble(item.optString("role"), item.optString("content"))
        }
        if (history.length() == 0) {
            addBubble("assistant", if (husseinAiEnglish)
                "Hello! Describe your project or ask me to help with code, architecture, debugging, or planning."
            else "أهلاً بيك. اكتب فكرتك أو سؤالك، وأساعدك بتحليل المشروع والبرمجة والتصميم وإصلاح الأخطاء.")
        }
        scroll.addView(transcript)
        page.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        val input = EditText(this).apply {
            hint = if (husseinAiEnglish) "Write your message..." else "اكتب رسالتك هنا..."
            setTextColor(0xFFFFFFFF.toInt())
            setHintTextColor(0xFF9AAABD.toInt())
            minLines = 2
            maxLines = 5
            gravity = Gravity.TOP or Gravity.START
            setPadding(dp(12), dp(10), dp(12), dp(10))
            background = android.graphics.drawable.GradientDrawable().apply {
                setColor(0xFF172235.toInt())
                cornerRadius = dp(12).toFloat()
            }
        }
        page.addView(input, LinearLayout.LayoutParams(-1, -2))
        val actions = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        val send = Button(this).apply {
            text = if (husseinAiEnglish) "Send" else "إرسال"
            isAllCaps = false
        }
        val clear = Button(this).apply {
            text = if (husseinAiEnglish) "Clear" else "مسح المحادثة"
            isAllCaps = false
            setOnClickListener {
                history.length().let { count ->
                    for (i in count - 1 downTo 0) history.remove(i)
                }
                prefs.edit().putString("messages", history.toString()).apply()
                transcript.removeAllViews()
                addBubble("assistant", if (husseinAiEnglish) "New conversation." else "بدأنا محادثة جديدة.")
            }
        }
        actions.addView(send, LinearLayout.LayoutParams(0, -2, 1f))
        actions.addView(clear)
        page.addView(actions, matchWrap())
        send.setOnClickListener {
            val prompt = input.text.toString().trim()
            if (prompt.isBlank()) return@setOnClickListener
            if (history.length() >= 24) {
                android.widget.Toast.makeText(this, "وصلت المحادثة إلى الحد الحالي. امسحها لبدء جلسة جديدة.", android.widget.Toast.LENGTH_LONG).show()
                return@setOnClickListener
            }
            val userMessage = JSONObject().put("role", "user").put("content", prompt)
            history.put(userMessage)
            addBubble("user", prompt)
            input.setText("")
            send.isEnabled = false
            val waiting = TextView(this).apply {
                text = if (husseinAiEnglish) "HUSSEIN AI is thinking..." else "حسين AI يفكر..."
                setTextColor(0xFF8BC7FF.toInt())
                setPadding(dp(8), dp(10), dp(8), dp(10))
            }
            transcript.addView(waiting)
            scroll.post { scroll.fullScroll(View.FOCUS_DOWN) }
            val requestMessages = org.json.JSONArray().put(
                JSONObject().put("role", "user").put("content", prompt)
            )
            val conversationId = prefs.getString("conversation_id", null) ?: java.util.UUID.randomUUID().toString().also {
                prefs.edit().putString("conversation_id", it).apply()
            }
            val selectedName = getPreferences(MODE_PRIVATE).getString("selected_project", "") ?: ""
            val selectedDir = if (selectedName.isNotBlank()) java.io.File(projectsRoot(), selectedName) else null
            val projectFilesContext = StringBuilder()
            if (selectedDir != null && selectedDir.isDirectory) {
                projectFiles(selectedDir).take(12).forEach { file ->
                    if (projectFilesContext.length < 6000) {
                        val relative = selectedDir.toPath().relativize(file.toPath()).toString()
                        val remaining = (6000 - projectFilesContext.length).coerceAtLeast(0)
                        val content = try { file.readText(Charsets.UTF_8).take(remaining.coerceAtMost(1800)) } catch (_: Exception) { "" }
                        projectFilesContext.append("\\n--- ").append(relative).append(" ---\\n").append(content)
                    }
                }
            }
            val requestBody = JSONObject()
                .put("messages", requestMessages)
                .put("conversation_id", conversationId)
                .put("project_title", selectedName)
                .put("project_context", projectFilesContext.toString())
            val token = accessToken
            thread {
                try {
                    val result = requestJson("/functions/v1/hussein-ai-chat", "POST", requestBody, token)
                    val reply = result.optString("reply")
                    if (reply.isBlank()) throw Exception("AI returned an empty response")
                    history.put(JSONObject().put("role", "assistant").put("content", reply))
                    prefs.edit().putString("messages", history.toString()).apply()
                    runOnUiThread {
                        transcript.removeView(waiting)
                        addBubble("assistant", reply)
                        send.isEnabled = true
                        scroll.post { scroll.fullScroll(View.FOCUS_DOWN) }
                    }
                } catch (e: Exception) {
                    history.remove(history.length() - 1)
                    prefs.edit().putString("messages", history.toString()).apply()
                    runOnUiThread {
                        transcript.removeView(waiting)
                        addBubble("assistant", "تعذر الاتصال بالمساعد: " + (e.message ?: "خطأ غير معروف") +
                            "\\nتأكد من تفعيل مفتاح مزود الذكاء الاصطناعي في إعدادات الخادم.")
                        send.isEnabled = true
                        scroll.post { scroll.fullScroll(View.FOCUS_DOWN) }
                    }
                }
            }
        }
        dialog.setContentView(page)
        dialog.show()
        dialog.window?.setBackgroundDrawableResource(android.R.color.transparent)
        dialog.window?.setLayout(
            android.view.ViewGroup.LayoutParams.MATCH_PARENT,
            android.view.ViewGroup.LayoutParams.MATCH_PARENT
        )
    }

'''
if src.count(marker) != 1:
    raise SystemExit("Could not locate project discovery insertion point")
src = src.replace(marker, methods + marker, 1)

# Extend only AI request timeout; ordinary CRUD keeps its existing timeout.
old_timeout = """        connection.readTimeout = 20000"""
new_timeout = """        connection.readTimeout = if (path == "/functions/v1/hussein-ai-chat") 65000 else 20000"""
if src.count(old_timeout) != 1:
    raise SystemExit("Could not locate request timeout setting")
src = src.replace(old_timeout, new_timeout, 1)

# Restore the owner-scoped cloud conversation on opening the chat.
old_show = """        dialog.show()
        dialog.window?.setBackgroundDrawableResource(android.R.color.transparent)"""
new_show = """        dialog.show()
        val loadBody = JSONObject().put("action", "load").put("conversation_id",
            prefs.getString("conversation_id", null) ?: java.util.UUID.randomUUID().toString().also {
                prefs.edit().putString("conversation_id", it).apply()
            })
        val loadToken = accessToken
        thread {
            try {
                val loaded = requestJson("/functions/v1/hussein-ai-chat", "POST", loadBody, loadToken)
                val cloudMessages = loaded.optJSONObject("conversation")?.optJSONArray("messages")
                if (cloudMessages != null) runOnUiThread {
                    for (i in history.length() - 1 downTo 0) history.remove(i)
                    for (i in 0 until cloudMessages.length()) {
                        val item = cloudMessages.optJSONObject(i) ?: continue
                        history.put(JSONObject(item.toString()))
                    }
                    prefs.edit().putString("messages", history.toString()).apply()
                    transcript.removeAllViews()
                    for (i in 0 until history.length()) {
                        val item = history.optJSONObject(i) ?: continue
                        addBubble(item.optString("role"), item.optString("content"))
                    }
                    scroll.post { scroll.fullScroll(View.FOCUS_DOWN) }
                }
            } catch (_: Exception) {
                // Keep local conversation history if cloud restore is unavailable.
            }
        }
        dialog.window?.setBackgroundDrawableResource(android.R.color.transparent)"""
if src.count(old_show) != 1:
    raise SystemExit("Could not locate chat dialog show anchor")
src = src.replace(old_show, new_show, 1)
main.write_text(src, encoding="utf-8")
print("Added live authenticated HUSSEIN AI chat UI with per-account local conversation history")
