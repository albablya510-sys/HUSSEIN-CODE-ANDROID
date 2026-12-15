from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")

anchor = '''        content.addView(analyzerButton, android.widget.LinearLayout.LayoutParams(-1, -2))'''
if src.count(anchor) != 1:
    raise SystemExit("Could not uniquely locate project analyzer button")
button = r'''
        val designReviewButton = Button(this).apply {
            text = if (husseinAiEnglish) "Review & approve project designs" else "مراجعة واعتماد تصاميم المشروع"
            isAllCaps = false
            setOnClickListener { showDesignReviewProjectChooser() }
        }
        content.addView(designReviewButton, android.widget.LinearLayout.LayoutParams(-1, -2))
'''
src = src.replace(anchor, anchor + "\n" + button.rstrip(), 1)

marker = "    private fun looksLikeWebProject(source: String): Boolean {"
if src.count(marker) != 1:
    raise SystemExit("Could not uniquely locate method insertion point")

methods = r'''
    private fun showDesignReviewProjectChooser() {
        val projects = projectsRoot().listFiles()
            ?.filter { it.isDirectory && !it.name.startsWith(".") && java.io.File(it, "docs").isDirectory }
            ?.sortedBy { it.name.lowercase() } ?: emptyList()
        val arabic = !husseinAiEnglish
        if (projects.isEmpty()) {
            android.widget.Toast.makeText(this,
                if (arabic) "لا توجد مشاريع تحتوي على مستندات تصميم." else "No projects with design documents were found.",
                android.widget.Toast.LENGTH_LONG).show()
            return
        }
        AlertDialog.Builder(this)
            .setTitle(if (arabic) "اختر مشروعاً لمراجعة التصاميم" else "Choose a project for design review")
            .setItems(projects.map { "📁 " + it.name }.toTypedArray()) { _, index ->
                showProjectDesignDocuments(projects[index])
            }
            .setNegativeButton(if (arabic) "إغلاق" else "Close", null)
            .show()
    }

    private fun showProjectDesignDocuments(project: java.io.File) {
        val arabic = !husseinAiEnglish
        val docsDir = java.io.File(project, "docs")
        val candidates = listOf(
            "docs/REQUIREMENTS.md", "docs/ARCHITECTURE.md", "docs/TEST_PLAN.md",
            "docs/IDEA_ANALYSIS.md", "docs/SCREEN_MAP.md", "docs/DATA_MODEL.md",
            "docs/DATABASE_SCHEMA_DRAFT.md", "docs/USER_FLOWS.md", "README.md"
        )
        val documents = candidates.map { java.io.File(project, it) }.filter { it.isFile }
        if (documents.isEmpty()) {
            android.widget.Toast.makeText(this,
                if (arabic) "لم يتم العثور على مستندات قابلة للمراجعة." else "No reviewable documents were found.",
                android.widget.Toast.LENGTH_LONG).show()
            return
        }
        val statusFile = java.io.File(project, "DESIGN_REVIEW_STATUS.txt")
        val statusMap = try {
            statusFile.readLines(Charsets.UTF_8).mapNotNull { line ->
                val parts = line.split("|", limit = 3)
                if (parts.size >= 2) parts[0] to parts[1] else null
            }.toMap()
        } catch (_: Exception) { emptyMap() }
        val labels = documents.map { file ->
            val relative = project.toPath().relativize(file.toPath()).toString()
            val status = statusMap[relative] ?: "PENDING"
            val mark = when (status) {
                "APPROVED" -> "✓"
                "REVISION" -> "↻"
                else -> "○"
            }
            mark + "  " + relative
        }.toTypedArray()
        AlertDialog.Builder(this)
            .setTitle((if (arabic) "مستندات المشروع: " else "Project documents: ") + project.name)
            .setItems(labels) { _, index -> openProjectDesignDocument(project, documents[index]) }
            .setNegativeButton(if (arabic) "إغلاق" else "Close", null)
            .show()
    }

    private fun openProjectDesignDocument(project: java.io.File, document: java.io.File) {
        val arabic = !husseinAiEnglish
        val relative = project.toPath().relativize(document.toPath()).toString()
        val editor = android.widget.EditText(this).apply {
            setText(try { document.readText(Charsets.UTF_8) } catch (_: Exception) { "" })
            setTextColor(android.graphics.Color.WHITE)
            setHintTextColor(android.graphics.Color.LTGRAY)
            textSize = 14f
            gravity = android.view.Gravity.TOP or android.view.Gravity.START
            setPadding(18, 14, 18, 14)
            minLines = 12
            setHorizontallyScrolling(false)
            inputType = android.text.InputType.TYPE_CLASS_TEXT or
                android.text.InputType.TYPE_TEXT_FLAG_MULTI_LINE or
                android.text.InputType.TYPE_TEXT_FLAG_CAP_SENTENCES
        }
        val scroll = android.widget.ScrollView(this).apply {
            addView(editor, android.widget.ScrollView.LayoutParams(-1, -2))
            setPadding(4, 4, 4, 4)
        }
        val dialog = AlertDialog.Builder(this)
            .setTitle((if (arabic) "مراجعة: " else "Review: ") + relative)
            .setView(scroll)
            .setPositiveButton(if (arabic) "اعتماد المستند" else "Approve document", null)
            .setNeutralButton(if (arabic) "حفظ كمسودة" else "Save as draft", null)
            .setNegativeButton(if (arabic) "إرجاع للتعديل" else "Return for revision", null)
            .create()
        dialog.setOnShowListener {
            dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener {
                saveDesignReviewDecision(project, document, editor.text.toString(), "APPROVED")
                dialog.dismiss()
                showProjectDesignDocuments(project)
            }
            dialog.getButton(AlertDialog.BUTTON_NEUTRAL).setOnClickListener {
                saveDesignReviewDecision(project, document, editor.text.toString(), "DRAFT")
                dialog.dismiss()
                showProjectDesignDocuments(project)
            }
            dialog.getButton(AlertDialog.BUTTON_NEGATIVE).setOnClickListener {
                saveDesignReviewDecision(project, document, editor.text.toString(), "REVISION")
                dialog.dismiss()
                showProjectDesignDocuments(project)
            }
        }
        dialog.show()
    }

    private fun saveDesignReviewDecision(
        project: java.io.File,
        document: java.io.File,
        content: String,
        decision: String
    ) {
        val arabic = !husseinAiEnglish
        val relative = project.toPath().relativize(document.toPath()).toString()
        try {
            document.parentFile?.mkdirs()
            document.writeText(content, Charsets.UTF_8)
            val now = java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss", java.util.Locale.getDefault())
                .format(java.util.Date())
            val statusFile = java.io.File(project, "DESIGN_REVIEW_STATUS.txt")
            val statuses = try {
                statusFile.readLines(Charsets.UTF_8).filter { it.substringBefore("|") != relative }.toMutableList()
            } catch (_: Exception) { mutableListOf<String>() }
            statuses.add(relative + "|" + decision + "|" + now)
            statusFile.writeText(statuses.joinToString("\n") + "\n", Charsets.UTF_8)
            val historyFile = java.io.File(project, "DESIGN_DECISIONS.md")
            val label = when (decision) {
                "APPROVED" -> if (arabic) "اعتماد" else "Approved"
                "REVISION" -> if (arabic) "إرجاع للتعديل" else "Returned for revision"
                else -> if (arabic) "حفظ كمسودة" else "Saved as draft"
            }
            historyFile.appendText("- " + now + " | " + label + " | " + relative + "\n", Charsets.UTF_8)
            android.widget.Toast.makeText(this,
                if (arabic) "تم حفظ المستند وتسجيل القرار: " + label else "Document saved; decision recorded: " + label,
                android.widget.Toast.LENGTH_LONG).show()
        } catch (e: Exception) {
            android.widget.Toast.makeText(this,
                (if (arabic) "تعذر حفظ المراجعة: " else "Could not save review: ") + (e.message ?: ""),
                android.widget.Toast.LENGTH_LONG).show()
        }
    }

'''
src = src.replace(marker, methods + marker, 1)
main.write_text(src, encoding="utf-8")
print("Added editable project design review and approval workflow")
