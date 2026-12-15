from pathlib import Path
import re

p = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
s = p.read_text(encoding="utf-8")

def replace_function(name: str, replacement: str):
    global s
    pattern = rf"(?ms)^    private fun {re.escape(name)}\(.*?(?=^    private fun |^    override fun |\Z)"
    matches = list(re.finditer(pattern, s))
    if len(matches) != 1:
        raise SystemExit(f"{name}: expected exactly one function, found {len(matches)}")
    s = s[:matches[0].start()] + replacement.rstrip() + "\n\n" + s[matches[0].end():]

create_fn = r"""
    private fun showCreateAccountDialog() {
        if (!primaryOwner || accessToken.isNullOrBlank()) return
        val fullName = EditText(this).apply {
            hint = t("الاسم الكامل", "Full name")
            setSingleLine(true)
        }
        val username = EditText(this).apply {
            hint = t("اسم المستخدم (مثال: ali_92)", "Username (e.g. ali_92)")
            setSingleLine(true)
        }
        val phone = EditText(this).apply {
            hint = t("رقم الهاتف 07XXXXXXXXX", "Phone 07XXXXXXXXX")
            inputType = android.text.InputType.TYPE_CLASS_PHONE
            setSingleLine(true)
        }
        val password = EditText(this).apply {
            hint = t("كلمة مرور (10 أحرف على الأقل)", "Password (at least 10 characters)")
            inputType = android.text.InputType.TYPE_CLASS_TEXT or android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD
            setSingleLine(true)
        }
        val roleValues = listOf("member", "project_manager", "developer", "designer")
        val role = Spinner(this).apply {
            adapter = ArrayAdapter(this@MainActivity, android.R.layout.simple_spinner_dropdown_item,
                roleValues.map { accountRoleLabel(it) })
        }
        val content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(8), dp(20), dp(4))
            addView(fullName, matchWrap())
            addView(username, matchWrap())
            addView(phone, matchWrap())
            addView(password, matchWrap())
            addView(role, matchWrap())
        }
        val dialog = AlertDialog.Builder(this)
            .setTitle(t("إنشاء حساب جديد", "Create new account"))
            .setView(ScrollView(this).apply { addView(content) })
            .setNegativeButton(t("إلغاء", "Cancel"), null)
            .setPositiveButton(t("إنشاء", "Create"), null)
            .create()
        dialog.setOnShowListener {
            dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener {
                val nameValue = fullName.text.toString().trim()
                val usernameValue = username.text.toString().trim().removePrefix("@")
                val normalized = normalizeIraqiPhone(phone.text.toString())
                val pass = password.text.toString()
                if (nameValue.length !in 2..80 ||
                    !Regex("^[A-Za-z0-9_.-]{3,24}$").matches(usernameValue) ||
                    normalized == null || pass.length !in 10..72) {
                    Toast.makeText(
                        this,
                        t("أدخل الاسم واسم مستخدم صحيحاً ورقم الهاتف وكلمة مرور من 10 إلى 72 حرفاً",
                          "Enter a name, valid username, phone and a 10–72 character password"),
                        Toast.LENGTH_LONG
                    ).show()
                    return@setOnClickListener
                }
                val button = dialog.getButton(AlertDialog.BUTTON_POSITIVE)
                button.isEnabled = false
                thread {
                    try {
                        val payload = JSONObject()
                            .put("full_name", nameValue)
                            .put("username", usernameValue)
                            .put("phone", normalized)
                            .put("password", pass)
                            .put("role", roleValues[role.selectedItemPosition])
                        requestJson("/functions/v1/owner-create-user", "POST", payload, accessToken)
                        runOnUiThread {
                            dialog.dismiss()
                            Toast.makeText(this@MainActivity, t("تم إنشاء الحساب بنجاح", "Account created successfully"), Toast.LENGTH_LONG).show()
                            showOwnerAccountDialog()
                        }
                    } catch (e: Exception) {
                        runOnUiThread {
                            button.isEnabled = true
                            Toast.makeText(this@MainActivity, authError(e.message ?: "Create account failed"), Toast.LENGTH_LONG).show()
                        }
                    }
                }
            }
        }
        dialog.show()
    }
"""

list_fn = r"""
    private fun showOwnerAccountDialog() {
        if (!primaryOwner || accessToken.isNullOrBlank()) return
        val token = accessToken ?: return
        val loading = TextView(this).apply {
            text = t("جارٍ تحميل الحسابات...", "Loading accounts...")
            textSize = 16f
            gravity = Gravity.CENTER
            setPadding(dp(20), dp(24), dp(20), dp(24))
        }
        val content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(12), dp(8), dp(12), dp(8))
            addView(loading, matchWrap())
        }
        val accountScroll = ScrollView(this).apply { addView(content) }
        val dialog = AlertDialog.Builder(this)
            .setTitle(t("الحسابات المسجلة", "Registered accounts"))
            .setView(accountScroll)
            .setNegativeButton(t("إغلاق", "Close"), null)
            .setPositiveButton(t("إضافة حساب", "Add account"), null)
            .create()
        dialog.setOnShowListener {
            dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener {
                dialog.dismiss()
                showCreateAccountDialog()
            }
        }
        dialog.show()

        thread {
            try {
                val result = requestJson("/functions/v1/owner-manage-users", "POST",
                    JSONObject().put("action", "list"), token)
                val users = result.optJSONArray("users") ?: org.json.JSONArray()
                runOnUiThread {
                    if (isFinishing || isDestroyed || !dialog.isShowing) return@runOnUiThread
                    content.removeAllViews()
                    if (users.length() == 0) {
                        content.addView(TextView(this).apply {
                            text = t("لا توجد حسابات إضافية حالياً", "No additional accounts")
                            gravity = Gravity.CENTER
                            setPadding(dp(8), dp(24), dp(8), dp(24))
                        }, matchWrap())
                    }
                    for (i in 0 until users.length()) {
                        val user = users.optJSONObject(i) ?: continue
                        val id = user.optString("id")
                        val name = user.optString("full_name").ifBlank { t("بدون اسم", "No name") }
                        val username = user.optString("username").ifBlank { "—" }
                        val phoneNumber = user.optString("phone").ifBlank { "—" }
                        val roleValue = user.optString("role", "member")
                        val statusValue = user.optString("status", "active")
                        val enabled = statusValue == "active"
                        val row = LinearLayout(this).apply {
                            orientation = LinearLayout.VERTICAL
                            setPadding(dp(10), dp(10), dp(10), dp(10))
                        }
                        row.addView(TextView(this).apply {
                            text = name
                            textSize = 18f
                            typeface = Typeface.DEFAULT_BOLD
                            setTextColor(0xFF10243A.toInt())
                        }, matchWrap())
                        row.addView(TextView(this).apply {
                            text = t("اسم المستخدم: ", "Username: ") + "@"+username
                            textSize = 14f
                        }, matchWrap())
                        row.addView(TextView(this).apply {
                            text = t("الهاتف: ", "Phone: ") + phoneNumber
                            textSize = 14f
                        }, matchWrap())
                        row.addView(TextView(this).apply {
                            text = t("نوع الحساب: ", "Account type: ") + accountRoleLabel(roleValue)
                            textSize = 14f
                        }, matchWrap())
                        row.addView(TextView(this).apply {
                            text = t("الحالة: ", "Status: ") +
                                if (enabled) t("نشط", "Active") else t("معطّل", "Disabled")
                            textSize = 14f
                            setTextColor(if (enabled) 0xFF18794E.toInt() else 0xFFB3261E.toInt())
                        }, matchWrap())
                        val actions = LinearLayout(this).apply {
                            orientation = LinearLayout.HORIZONTAL
                        }
                        val roleButton = Button(this).apply {
                            text = t("تغيير النوع", "Change type")
                            isAllCaps = false
                            setOnClickListener {
                                showChangeAccountRoleDialog(id, roleValue, token) {
                                    dialog.dismiss()
                                    showOwnerAccountDialog()
                                }
                            }
                        }
                        actions.addView(roleButton, LinearLayout.LayoutParams(0, dp(46), 1f))
                        val statusButton = Button(this).apply {
                            text = if (enabled) t("تعطيل الحساب", "Disable account") else t("إعادة التفعيل", "Reactivate")
                            isAllCaps = false
                            setOnClickListener {
                                val target = if (enabled) "disabled" else "active"
                                AlertDialog.Builder(this@MainActivity)
                                    .setTitle(if (enabled) t("تعطيل الحساب؟", "Disable account?") else t("إعادة تفعيل الحساب؟", "Reactivate account?"))
                                    .setMessage(if (enabled)
                                        t("لن يتمكن المستخدم من تسجيل الدخول ما دام الحساب معطّلاً.", "The user will not be able to sign in while disabled.")
                                        else t("سيتمكن المستخدم من تسجيل الدخول مجدداً.", "The user will be able to sign in again."))
                                    .setNegativeButton(t("إلغاء", "Cancel"), null)
                                    .setPositiveButton(t("تأكيد", "Confirm")) { _, _ ->
                                        thread {
                                            try {
                                                requestJson("/functions/v1/owner-manage-users", "POST",
                                                    JSONObject().put("action", "set_status")
                                                        .put("user_id", id).put("status", target), token)
                                                runOnUiThread {
                                                    dialog.dismiss()
                                                    Toast.makeText(this@MainActivity, t("تم تحديث حالة الحساب", "Account status updated"), Toast.LENGTH_SHORT).show()
                                                    showOwnerAccountDialog()
                                                }
                                            } catch (e: Exception) {
                                                runOnUiThread {
                                                    Toast.makeText(this@MainActivity, authError(e.message ?: "Status update failed"), Toast.LENGTH_LONG).show()
                                                }
                                            }
                                        }
                                    }.show()
                            }
                        }
                        actions.addView(statusButton, LinearLayout.LayoutParams(0, dp(46), 1f))
                        row.addView(actions, matchWrap())
                        content.addView(row, matchWrap())
                        if (i < users.length() - 1) content.addView(View(this).apply {
                            setBackgroundColor(0xFFE0E6ED.toInt())
                        }, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, dp(1)))
                    }
                    accountScroll.post { accountScroll.scrollTo(0, 0) }
                }
            } catch (e: Exception) {
                runOnUiThread {
                    if (!isFinishing && !isDestroyed && dialog.isShowing) {
                        loading.text = authError(e.message ?: "Could not load accounts")
                    }
                }
            }
        }
    }
"""

role_fn = r"""
    private fun showChangeAccountRoleDialog(
        userId: String,
        currentRole: String,
        token: String,
        onUpdated: () -> Unit
    ) {
        if (!primaryOwner || accessToken.isNullOrBlank()) return
        val roles = listOf("member", "project_manager", "developer", "designer")
        val spinner = Spinner(this).apply {
            adapter = ArrayAdapter(this@MainActivity, android.R.layout.simple_spinner_dropdown_item,
                roles.map { accountRoleLabel(it) })
            setSelection(roles.indexOf(currentRole).coerceAtLeast(0))
        }
        AlertDialog.Builder(this)
            .setTitle(t("تغيير نوع الحساب", "Change account type"))
            .setView(spinner)
            .setNegativeButton(t("إلغاء", "Cancel"), null)
            .setPositiveButton(t("حفظ", "Save")) { _, _ ->
                val newRole = roles[spinner.selectedItemPosition]
                thread {
                    try {
                        requestJson("/functions/v1/owner-manage-users", "POST",
                            JSONObject().put("action", "update_role")
                                .put("user_id", userId).put("role", newRole), token)
                        runOnUiThread {
                            Toast.makeText(this@MainActivity, t("تم تحديث نوع الحساب", "Account type updated"), Toast.LENGTH_SHORT).show()
                            onUpdated()
                        }
                    } catch (e: Exception) {
                        runOnUiThread {
                            Toast.makeText(this@MainActivity, authError(e.message ?: "Role update failed"), Toast.LENGTH_LONG).show()
                        }
                    }
                }
            }.show()
    }
"""

role_label = r"""
    private fun accountRoleLabel(role: String): String = when (role) {
        "member" -> t("عضو", "Member")
        "project_manager" -> t("مدير مشروع", "Project manager")
        "developer" -> t("مطوّر", "Developer")
        "designer" -> t("مصمّم", "Designer")
        else -> role
    }
"""

replace_function("showCreateAccountDialog", create_fn)
replace_function("showOwnerAccountDialog", list_fn)
replace_function("showChangeAccountRoleDialog", role_fn)
# Replace role label helper if present, otherwise insert it before the account list.
if re.search(r"(?m)^    private fun accountRoleLabel\(", s):
    replace_function("accountRoleLabel", role_label)
else:
    marker = "    private fun showOwnerAccountDialog()"
    if s.count(marker) != 1:
        raise SystemExit("Could not insert account role labels")
    s = s.replace(marker, role_label + "\n" + marker, 1)

p.write_text(s, encoding="utf-8")
print("Added named account records, role/status display, owner disable/reactivate controls, and account creation fields")
