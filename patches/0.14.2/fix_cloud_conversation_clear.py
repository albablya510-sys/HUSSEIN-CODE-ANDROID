from pathlib import Path

path = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = path.read_text(encoding="utf-8")

old = """            setOnClickListener {
                history.length().let { count ->
                    for (i in count - 1 downTo 0) history.remove(i)
                }
                prefs.edit().putString("messages", history.toString()).apply()
                transcript.removeAllViews()
                addBubble("assistant", if (husseinAiEnglish) "New conversation." else "بدأنا محادثة جديدة.")
            }
        }
        actions.addView(send, LinearLayout.LayoutParams(0, -2, 1f))"""
new = """            setOnClickListener {
                val oldConversationId = prefs.getString("conversation_id", null)
                val clearBody = JSONObject().put("action", "clear").put("conversation_id", oldConversationId)
                val clearToken = accessToken
                isEnabled = false
                thread {
                    try {
                        requestJson("/functions/v1/hussein-ai-chat", "POST", clearBody, clearToken)
                    } catch (_: Exception) {
                        // Local history is still cleared; server-side history can be retried later.
                    }
                    prefs.edit().remove("conversation_id").putString("messages", "[]").apply()
                    for (i in history.length() - 1 downTo 0) history.remove(i)
                    runOnUiThread {
                        transcript.removeAllViews()
                        addBubble("assistant", if (husseinAiEnglish) "New conversation." else "بدأنا محادثة جديدة.")
                        isEnabled = true
                    }
                }
            }
        }
        actions.addView(send, LinearLayout.LayoutParams(0, -2, 1f))"""
if src.count(old) != 1:
    raise SystemExit("Cloud conversation clear anchor not found exactly once")
src = src.replace(old, new, 1)
src = src.replace('if (history.length() >= 24)', 'if (history.length() >= 100)', 1)
src = src.replace('"وصلت المحادثة إلى الحد الحالي. امسحها لبدء جلسة جديدة."', '"وصلت المحادثة إلى الحد الأقصى. امسحها لبدء جلسة جديدة."', 1)
path.write_text(src, encoding="utf-8")
print("Added cloud conversation deletion and raised local retained-history cap to 100")
