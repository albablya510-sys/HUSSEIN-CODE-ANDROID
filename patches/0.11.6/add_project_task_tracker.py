from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")

anchor = '''        content.addView(approvalsButton, android.widget.LinearLayout.LayoutParams(-1, -2))'''
if src.count(anchor) != 1:
    raise SystemExit("Could not uniquely locate approvals button")
button = r'''
        val tasksButton = Button(this).apply {
            text = if (husseinAiEnglish) "Project task tracker" else "متابعة مهام المشروع"
            isAllCaps = false
            setOnClickListener { showAiTaskProjectChooser() }
        }
        content.addView(tasksButton, android.widget.LinearLayout.LayoutParams(-1, -2))
'''
src = src.replace(anchor, anchor + "\n" + button.rstrip(), 1)

marker = "    private fun looksLikeWebProject(source: String): Boolean {"
if src.count(marker) != 1:
    raise SystemExit("Could not uniquely locate insertion point")
methods = r'''
    private fun showAiTaskProjectChooser() {
        val projects = projectsRoot().listFiles()
            ?.filter { it.isDirectory && !it.name.startsWith(".") && java.io.File(it, "TASKS.md").isFile }
            ?.sortedBy { it.name.lowercase() } ?: emptyList()
        val arabic = !husseinAiEnglish
        if (projects.isEmpty()) {
            android.widget.Toast.makeText(this,
                if (arabic) "لا توجد مشاريع تحتوي على قائمة مهام." else "No projects with task lists were found.",
                android.widget.Toast.LENGTH_LONG).show()
            return
        }
        AlertDialog.Builder(this)
            .setTitle(if (arabic) "اختر مشروعاً لمتابعة مهامه" else "Choose a project to track")
            .setItems(projects.map { "📁 " + it.name }.toTypedArray()) { _, index ->
                showProjectTaskTracker(projects[index])
            }
            .setNegativeButton(if (arabic) "إغلاق" else "Close", null)
            .show()
    }

    private fun showProjectTaskTracker(project: java.io.File) {
        val arabic = !husseinAiEnglish
        val tasksFile = java.io.File(project, "TASKS.md")
        val tasks = try {
            tasksFile.readLines(Charsets.UTF_8)
                .map { it.trim() }
                .filter { it.startsWith("- [ ]") || it.startsWith("- [x]") || it.startsWith("- [X]") }
                .map { it.substring(5).trim() }
        } catch (_: Exception) { emptyList() }
        if (tasks.isEmpty()) {
            AlertDialog.Builder(this)
                .setMessage(if (arabic) "لم يتم العثور على مهام قابلة للمتابعة في هذا المشروع." else "No trackable tasks were found in this project.")
                .setPositiveButton(if (arabic) "حسناً" else "OK", null).show()
            return
        }
        val stateFile = java.io.File(project, "TASK_PROGRESS.txt")
        val saved = try { stateFile.readLines().map { it.trim() == "1" } } catch (_: Exception) { emptyList() }
        val checked = BooleanArray(tasks.size) { index -> saved.getOrNull(index) ?: false }
        val labels = tasks.mapIndexed { index, task -> (index + 1).toString() + ". " + task }.toTypedArray()
        val done = checked.count { it }
        AlertDialog.Builder(this)
            .setTitle((if (arabic) "مهام المشروع: " else "Project tasks: ") + project.name)
            .setMultiChoiceItems(labels, checked) { _, which, isChecked -> checked[which] = isChecked }
            .setPositiveButton(if (arabic) "حفظ التقدم" else "Save progress") { _, _ ->
                try {
                    stateFile.writeText(checked.joinToString("\n") { if (it) "1" else "0" }, Charsets.UTF_8)
                    val count = checked.count { it }
                    val percent = (count * 100) / tasks.size
                    android.widget.Toast.makeText(this,
                        (if (arabic) "تم حفظ التقدم: " else "Progress saved: ") + count + "/" + tasks.size + " (" + percent + "%)",
                        android.widget.Toast.LENGTH_LONG).show()
                    showProjectTaskTracker(project)
                } catch (e: Exception) {
                    android.widget.Toast.makeText(this,
                        (if (arabic) "تعذر حفظ المهام: " else "Could not save tasks: ") + (e.message ?: ""),
                        android.widget.Toast.LENGTH_LONG).show()
                }
            }
            .setNegativeButton(if (arabic) "إغلاق" else "Close", null)
            .show()
    }

'''
src = src.replace(marker, methods + marker, 1)
main.write_text(src, encoding="utf-8")
print("Added persistent project task tracker")
