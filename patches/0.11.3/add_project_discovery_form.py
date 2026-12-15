from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")
old_call = "                    createProjectPlanFromIdea(idea, dialog)"
if src.count(old_call) != 1: raise SystemExit("Planner callback not unique")
src = src.replace(old_call, "                    showProjectDiscoveryForm(idea, dialog)", 1)
old_sig = "private fun createProjectPlanFromIdea(idea: String, parentDialog: android.app.Dialog)"
new_sig = "private fun createProjectPlanFromIdea(idea: String, parentDialog: android.app.Dialog, projectType: String, platform: String, audience: String, storage: String, features: String)"
if src.count(old_sig) != 1: raise SystemExit("Planner signature not unique")
src = src.replace(old_sig, new_sig, 1)

form = r'''
    private fun showProjectDiscoveryForm(idea: String, parentDialog: android.app.Dialog) {
        val arabic = !husseinAiEnglish
        val form = android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.VERTICAL
            setPadding(18, 12, 18, 12)
        }
        fun field(label: String, hint: String, multiline: Boolean = false): android.widget.EditText {
            form.addView(android.widget.TextView(this).apply {
                text = label
                textSize = 14f
                setTextColor(android.graphics.Color.WHITE)
                setPadding(2, 8, 2, 4)
            })
            return android.widget.EditText(this).apply {
                this.hint = hint
                setTextColor(android.graphics.Color.WHITE)
                setHintTextColor(android.graphics.Color.LTGRAY)
                setPadding(12, 10, 12, 10)
                minLines = if (multiline) 2 else 1
                gravity = android.view.Gravity.TOP or android.view.Gravity.START
                background = android.graphics.drawable.GradientDrawable().apply {
                    setColor(android.graphics.Color.rgb(22, 34, 53))
                    cornerRadius = 12f
                    setStroke(1, android.graphics.Color.rgb(60, 82, 112))
                }
                form.addView(this, android.widget.LinearLayout.LayoutParams(-1, -2))
            }
        }
        fun spinner(label: String, options: Array<String>): android.widget.Spinner {
            form.addView(android.widget.TextView(this).apply {
                text = label
                textSize = 14f
                setTextColor(android.graphics.Color.WHITE)
                setPadding(2, 8, 2, 4)
            })
            return android.widget.Spinner(this).apply {
                adapter = android.widget.ArrayAdapter(this@MainActivity, android.R.layout.simple_spinner_dropdown_item, options)
                form.addView(this, android.widget.LinearLayout.LayoutParams(-1, -2))
            }
        }
        val type = spinner(if (arabic) "نوع المشروع" else "Project type",
            if (arabic) arrayOf("تطبيق هاتف", "موقع ويب", "برنامج حاسوب", "نظام إدارة", "لعبة", "مشروع آخر")
            else arrayOf("Mobile app", "Website", "Desktop software", "Management system", "Game", "Other"))
        val platform = spinner(if (arabic) "المنصة المستهدفة" else "Target platform",
            if (arabic) arrayOf("Android", "iPhone / iOS", "الويب", "Windows", "متعدد المنصات", "غير محدد")
            else arrayOf("Android", "iPhone / iOS", "Web", "Windows", "Cross-platform", "Not decided"))
        val audience = field(if (arabic) "من سيستخدم المشروع؟" else "Who will use the project?",
            if (arabic) "مثال: المالك والموظفون والعملاء" else "Example: owner, staff and customers")
        val storage = spinner(if (arabic) "طريقة حفظ البيانات" else "Data storage",
            if (arabic) arrayOf("داخل الجهاز", "قاعدة بيانات سحابية", "داخل الجهاز والسحابة", "غير محدد")
            else arrayOf("On device", "Cloud database", "Local and cloud", "Not decided"))
        val features = field(if (arabic) "أهم الوظائف المطلوبة" else "Most important features",
            if (arabic) "اكتب الوظائف وافصل بينها بفاصلة" else "List key features, separated by commas", true)
        val scroll = android.widget.ScrollView(this).apply { addView(form) }
        AlertDialog.Builder(this)
            .setTitle(if (arabic) "تفاصيل المشروع" else "Project discovery")
            .setMessage(if (arabic) "أجب عن المعلومات المتوفرة. يمكن ترك الحقول غير المعروفة فارغة." else "Fill in what you know. Unknown fields may be left blank.")
            .setView(scroll)
            .setPositiveButton(if (arabic) "إنشاء الخطة" else "Generate plan") { _, _ ->
                createProjectPlanFromIdea(idea, parentDialog, type.selectedItem?.toString().orEmpty(),
                    platform.selectedItem?.toString().orEmpty(), audience.text.toString().trim(),
                    storage.selectedItem?.toString().orEmpty(), features.text.toString().trim())
            }
            .setNegativeButton(if (arabic) "رجوع" else "Back", null)
            .show()
    }

'''
anchor = "    private fun createProjectPlanFromIdea("
if src.count(anchor) != 1: raise SystemExit("Planner insertion anchor not unique")
src = src.replace(anchor, form + anchor, 1)

# Append structured discovery answers and a saved task checklist to the generated plan.
preview_anchor = "        val preview = android.widget.TextView(this).apply {"
append = r'''
        val discovery = if (arabic) {
            """

## معلومات اكتشاف المشروع
- نوع المشروع: $projectType
- المنصة المستهدفة: $platform
- المستخدمون المستهدفون: \${audience.ifBlank { "لم يحدد بعد" }}
- تخزين البيانات: $storage
- الوظائف ذات الأولوية: \${features.ifBlank { "تحدد بعد مراجعة المتطلبات" }}

## قائمة تنفيذ أولية
- [ ] اعتماد نطاق المشروع والمتطلبات.
- [ ] تحديد المستخدمين والصلاحيات.
- [ ] اعتماد تصميم الواجهات.
- [ ] اعتماد معمارية النظام والبيانات.
- [ ] تنفيذ الوظائف ذات الأولوية.
- [ ] اختبار الوظائف والأمان والأداء.
- [ ] مراجعة المالك والتسليم.
"""
        } else {
            """

## Project discovery
- Project type: $projectType
- Target platform: $platform
- Target users: \${audience.ifBlank { "Not defined yet" }}
- Data storage: $storage
- Priority features: \${features.ifBlank { "To be defined during requirements review" }}

## Initial delivery checklist
- [ ] Approve project scope and requirements.
- [ ] Define users and permissions.
- [ ] Approve interface design.
- [ ] Approve system and data architecture.
- [ ] Implement priority features.
- [ ] Test functionality, security and performance.
- [ ] Owner review and delivery.
"""
        }
        val completePlan = plan + discovery

'''
if src.count(preview_anchor) != 1: raise SystemExit("Plan preview anchor not unique")
src = src.replace(preview_anchor, append + preview_anchor, 1)
src = src.replace("            text = plan\n            textSize = 14f", "            text = completePlan\n            textSize = 14f", 1)
src = src.replace("writeText(plan, Charsets.UTF_8)", "writeText(completePlan, Charsets.UTF_8)", 1)
src = src.replace('java.io.File(projectDir, "IDEA.txt").writeText(cleanIdea + "\\n", Charsets.UTF_8)',
                  'java.io.File(projectDir, "IDEA.txt").writeText(cleanIdea + "\\n", Charsets.UTF_8)\n                    java.io.File(projectDir, "TASKS.md").writeText(discovery.substringAfter(if (arabic) "## قائمة تنفيذ أولية" else "## Initial delivery checklist"), Charsets.UTF_8)', 1)
main.write_text(src, encoding="utf-8")
print("Added guided project discovery form and execution checklist")
