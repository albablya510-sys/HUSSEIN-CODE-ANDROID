from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")
anchor = '''        content.addView(createPlanButton, android.widget.LinearLayout.LayoutParams(-1, -2).apply {
            topMargin = 10
            bottomMargin = 12
        })'''
if src.count(anchor) != 1:
    raise SystemExit("Could not uniquely locate create-plan button")
buttons = r'''
        val openProjectButton = Button(this).apply {
            text = if (husseinAiEnglish) "Open an existing project" else "فتح مشروع قائم"
            isAllCaps = false
            setOnClickListener { showAiProjectChooser(false) }
        }
        content.addView(openProjectButton, android.widget.LinearLayout.LayoutParams(-1, -2))
        val approvalsButton = Button(this).apply {
            text = if (husseinAiEnglish) "Project stages & approvals" else "مراحل المشاريع والموافقات"
            isAllCaps = false
            setOnClickListener { showAiProjectChooser(true) }
        }
        content.addView(approvalsButton, android.widget.LinearLayout.LayoutParams(-1, -2))
'''
src = src.replace(anchor, anchor + "\n" + buttons.rstrip(), 1)
marker = "    private fun looksLikeWebProject(source: String): Boolean {"
if src.count(marker) != 1:
    raise SystemExit("Could not uniquely locate method insertion point")
methods = r'''
    private fun showAiProjectChooser(showApprovals: Boolean) {
        val projects = projectsRoot().listFiles()
            ?.filter { it.isDirectory && !it.name.startsWith(".") }
            ?.sortedBy { it.name.lowercase() } ?: emptyList()
        val arabic = !husseinAiEnglish
        if (projects.isEmpty()) {
            android.widget.Toast.makeText(this,
                if (arabic) "لا توجد مشاريع. أنشئ مشروعاً أولاً." else "No projects yet. Create one first.",
                android.widget.Toast.LENGTH_LONG).show()
            return
        }
        AlertDialog.Builder(this)
            .setTitle(if (showApprovals) {
                if (arabic) "اختر مشروعاً لمراجعة مراحله" else "Choose a project to review"
            } else {
                if (arabic) "مشاريعي" else "My projects"
            })
            .setItems(projects.map { "📁 " + it.name }.toTypedArray()) { _, index ->
                val project = projects[index]
                getPreferences(MODE_PRIVATE).edit().putString("selected_project", project.name).apply()
                if (showApprovals) showProjectApprovalCenter(project) else showProjectFiles(project)
            }
            .setNegativeButton(if (arabic) "إغلاق" else "Close", null)
            .show()
    }

    private fun showProjectApprovalCenter(project: java.io.File) {
        val arabic = !husseinAiEnglish
        val stages = if (arabic) arrayOf(
            "تحليل المتطلبات", "تصميم الواجهات", "اعتماد المعمارية والبيانات",
            "التنفيذ والبرمجة", "الاختبار وضمان الجودة", "التسليم النهائي"
        ) else arrayOf(
            "Requirements analysis", "Interface design", "Architecture and data approval",
            "Implementation", "Testing and quality assurance", "Final delivery"
        )
        val progressFile = java.io.File(project, "PROJECT_STAGE.txt")
        val current = (progressFile.takeIf { it.isFile }?.readText()?.trim()?.toIntOrNull() ?: 0)
            .coerceIn(0, stages.size)
        val completed = current.coerceAtMost(stages.size)
        val nextStage = if (current < stages.size) stages[current] else
            if (arabic) "اكتملت جميع المراحل" else "All stages completed"
        val history = stages.mapIndexed { index, stage ->
            val mark = if (index < completed) "✓" else if (index == current) "●" else "○"
            mark + "  " + (index + 1).toString() + ". " + stage
        }.joinToString("\n")
        val message = (if (arabic) "المشروع: " else "Project: ") + project.name +
            "\n\n" + history + "\n\n" +
            (if (arabic) "المرحلة الحالية: " else "Current stage: ") + nextStage +
            "\n" + (if (arabic) "التقدم: " else "Progress: ") + completed + "/" + stages.size
        val builder = AlertDialog.Builder(this)
            .setTitle(if (arabic) "مراحل المشروع والموافقات" else "Project stages & approvals")
            .setMessage(message)
            .setNegativeButton(if (arabic) "إغلاق" else "Close", null)
        if (current < stages.size) {
            builder.setPositiveButton(if (arabic) "اعتماد المرحلة والانتقال" else "Approve stage & continue") { _, _ ->
                try {
                    progressFile.writeText((current + 1).toString(), Charsets.UTF_8)
                    val log = java.io.File(project, "APPROVAL_HISTORY.txt")
                    val entry = java.text.SimpleDateFormat("yyyy-MM-dd HH:mm", java.util.Locale.getDefault())
                        .format(java.util.Date()) + " | " + stages[current] + "\n"
                    log.appendText(entry, Charsets.UTF_8)
                    android.widget.Toast.makeText(this,
                        if (arabic) "تم اعتماد المرحلة" else "Stage approved",
                        android.widget.Toast.LENGTH_SHORT).show()
                    showProjectApprovalCenter(project)
                } catch (e: Exception) {
                    android.widget.Toast.makeText(this,
                        (if (arabic) "تعذر حفظ الموافقة: " else "Could not save approval: ") + (e.message ?: ""),
                        android.widget.Toast.LENGTH_LONG).show()
                }
            }
        } else {
            builder.setPositiveButton(if (arabic) "فتح المشروع" else "Open project") { _, _ ->
                showProjectFiles(project)
            }
        }
        builder.show()
    }

'''
src = src.replace(marker, methods + marker, 1)
main.write_text(src, encoding="utf-8")
print("Added project chooser and persistent project-stage approval center")
