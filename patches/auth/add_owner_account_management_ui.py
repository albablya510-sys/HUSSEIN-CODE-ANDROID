from pathlib import Path

p = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
s = p.read_text(encoding="utf-8")

old = "    private fun showOwnerAccountDialog() {\n        if (!primaryOwner || accessToken.isNullOrBlank()) return\n"
if s.count(old) != 1:
    raise SystemExit("Could not uniquely find existing owner account creation dialog")
s = s.replace(old, "    private fun showCreateAccountDialog() {\n        if (!primaryOwner || accessToken.isNullOrBlank()) return\n", 1)

anchor = "    private fun showCreateAccountDialog() {"
new_functions = r"""
    private fun accountRoleLabel(role: String): String = when (role) {
        "member" -> t("عضو", "Member")
        "project_manager" -> t("مدير مشروع", "Project manager")
        "developer" -> t("مطوّر", "Developer")
        "designer" -> t("مصمّم", "Designer")
        else -> role
    }

    private fun showOwnerAccountDialog() {
        if (!primaryOwner || accessToken.isNullOrBlank()) return

        val token = accessToken ?: return
        val loading = TextView(this).apply {
            text = t("جارٍ تحميل الحسابات...", "Loading accounts...")
            textSize = 16f
            gravity = Gravity.CENTER
            setPadding(dp(20), dp(24), dp(20), dp(24))
        }
        val dialog = AlertDialog.Builder(this)
            .setTitle(t("إدارة الحسابات", "Account management"))
            .setView(loading)
            .setNegativeButton(t("إغلاق", "Close"), null)
            .setPositiveButton(t("إنشاء حساب جديد", "Create account"), null)
            .create()
        dialog.setOnShowListener {
            dialog.getButton(-1).setOnClickListener {
                dialog.dismiss()
                showCreateAccountDialog()
            }
        }
        dialog.show()

        thread {
            try {
                val result = requestJson(
                    "/functions/v1/owner-manage-users",
                    "POST",
                    JSONObject().put("action", "list"),
                    token
                )
                val users = result.optJSONArray("users") ?: org.json.JSONArray()
                runOnUiThread {
                    if (isFinishing || isDestroyed) return@runOnUiThread
                    val content = LinearLayout(this).apply {
                        orientation = LinearLayout.VERTICAL
                        setPadding(dp(12), dp(8), dp(12), dp(8))
                    }
                    if (users.length() == 0) {
                        content.addView(TextView(this).apply {
                            text = t("لا توجد حسابات إضافية حالياً", "No additional accounts yet")
                            gravity = Gravity.CENTER
                            setPadding(0, dp(20), 0, dp(20))
                        }, matchWrap())
                    }
                    for (i in 0 until users.length()) {
                        val user = users.optJSONObject(i) ?: continue
                        val userId = user.optString("id")
                        val phoneNumber = user.optString("phone", "")
                        val roleValue = user.optString("role", "member")
                        val row = LinearLayout(this).apply {
                            orientation = LinearLayout.VERTICAL
                            setPadding(dp(8), dp(8), dp(8), dp(8))
                        }
                        row.addView(TextView(this).apply {
                            text = phoneNumber
                            textSize = 16f
                            typeface = Typeface.DEFAULT_BOLD
                        }, matchWrap())
                        row.addView(TextView(this).apply {
                            text = t("الصلاحية: ", "Role: ") + accountRoleLabel(roleValue)
                            textSize = 14f
                        }, matchWrap())
                        val change = Button(this).apply {
                            text = t("تغيير الصلاحية", "Change role")
                            isAllCaps = false
                            setOnClickListener {
                                showChangeAccountRoleDialog(userId, roleValue, token) {
                                    dialog.dismiss()
                                    showOwnerAccountDialog()
                                }
                            }
                        }
                        row.addView(change, matchWrap())
                        content.addView(row, matchWrap())
                        if (i < users.length() - 1) {
                            content.addView(View(this).apply {
                                setBackgroundColor(0xFFE0E6ED.toInt())
                            }, LinearLayout.LayoutParams(
                                LinearLayout.LayoutParams.MATCH_PARENT, dp(1)
                            ))
                        }
                    }
                    val scroll = ScrollView(this).apply {
                        addView(content)
                    }
                    dialog.setView(scroll)
                }
            } catch (e: Exception) {
                runOnUiThread {
                    if (!isFinishing && !isDestroyed) {
                        loading.text = authError(e.message ?: "Could not load accounts")
                    }
                }
            }
        }
    }

    private fun showChangeAccountRoleDialog(
        userId: String,
        currentRole: String,
        token: String,
        onUpdated: () -> Unit
    ) {
        if (!primaryOwner || accessToken.isNullOrBlank()) return
        val roles = listOf("member", "project_manager", "developer", "designer")
        val spinner = Spinner(this).apply {
            adapter = ArrayAdapter(
                this@MainActivity,
                android.R.layout.simple_spinner_dropdown_item,
                roles.map { accountRoleLabel(it) }
            )
            setSelection(roles.indexOf(currentRole).coerceAtLeast(0))
        }
        AlertDialog.Builder(this)
            .setTitle(t("تغيير صلاحية الحساب", "Change account role"))
            .setView(spinner)
            .setNegativeButton(t("إلغاء", "Cancel"), null)
            .setPositiveButton(t("حفظ", "Save")) { _, _ ->
                val newRole = roles[spinner.selectedItemPosition]
                thread {
                    try {
                        requestJson(
                            "/functions/v1/owner-manage-users",
                            "POST",
                            JSONObject()
                                .put("action", "update_role")
                                .put("user_id", userId)
                                .put("role", newRole),
                            token
                        )
                        runOnUiThread {
                            Toast.makeText(
                                this,
                                t("تم تحديث الصلاحية. ستتجدد صلاحيات الحساب عند تحديث جلسته.", "Role updated. New permissions apply after the user's token refresh."),
                                Toast.LENGTH_LONG
                            ).show()
                            onUpdated()
                        }
                    } catch (e: Exception) {
                        runOnUiThread {
                            Toast.makeText(this, authError(e.message ?: "Role update failed"), Toast.LENGTH_LONG).show()
                        }
                    }
                }
            }
            .show()
    }

"""
if s.count(anchor) != 1:
    raise SystemExit("Could not find insertion point for account management functions")
s = s.replace(anchor, new_functions + anchor, 1)
p.write_text(s, encoding="utf-8")
print("Added owner-only account list and role-management UI backed by owner-manage-users Edge Function")
