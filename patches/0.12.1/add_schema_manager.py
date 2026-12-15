from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")

anchor = '''        content.addView(sqlDraftButton, android.widget.LinearLayout.LayoutParams(-1, -2))'''
if src.count(anchor) != 1:
    raise SystemExit("Could not uniquely locate SQL draft button")
button = r'''
        val schemaManagerButton = Button(this).apply {
            text = if (husseinAiEnglish) "Database schema manager" else "مدير مخطط قاعدة البيانات"
            isAllCaps = false
            setOnClickListener { showSchemaManagerProjectChooser() }
        }
        content.addView(schemaManagerButton, android.widget.LinearLayout.LayoutParams(-1, -2))
'''
src = src.replace(anchor, anchor + "\n" + button.rstrip(), 1)

marker = "    private fun looksLikeWebProject(source: String): Boolean {"
if src.count(marker) != 1:
    raise SystemExit("Could not uniquely locate schema manager insertion point")

methods = r'''
    private fun showSchemaManagerProjectChooser() {
        val arabic = !husseinAiEnglish
        val projects = projectsRoot().listFiles()
            ?.filter { it.isDirectory && java.io.File(it, "docs/DATABASE_SCHEMA_DRAFT.md").isFile }
            ?.sortedBy { it.name.lowercase() } ?: emptyList()
        if (projects.isEmpty()) {
            android.widget.Toast.makeText(this,
                if (arabic) "لا توجد مشاريع تحتوي على مسودة مخطط قاعدة بيانات." else "No projects with a database schema draft were found.",
                android.widget.Toast.LENGTH_LONG).show()
            return
        }
        AlertDialog.Builder(this)
            .setTitle(if (arabic) "اختر مشروعاً لإدارة المخطط" else "Choose a project to manage")
            .setItems(projects.map { "▤ " + it.name }.toTypedArray()) { _, index ->
                showSchemaManager(projects[index])
            }
            .setNegativeButton(if (arabic) "إغلاق" else "Close", null)
            .show()
    }

    private fun showSchemaManager(project: java.io.File) {
        val arabic = !husseinAiEnglish
        val schema = java.io.File(project, "docs/DATABASE_SCHEMA_DRAFT.md")
        val relationFile = java.io.File(project, "docs/RELATIONSHIPS_DRAFT.md")
        val source = try { schema.readText(Charsets.UTF_8) } catch (_: Exception) { "" }
        val tableRegex = Regex("""(?is)CREATE\s+TABLE\s+([A-Za-z_][A-Za-z0-9_]*)\s*\((.*?)\)\s*;""")
        val tables = tableRegex.findAll(source).map { it.groupValues[1] }.toList()
        val relationCount = try { relationFile.readLines(Charsets.UTF_8).count { it.contains("->") } } catch (_: Exception) { 0 }
        val summary = (if (arabic) "المشروع: " else "Project: ") + project.name +
            "\n" + (if (arabic) "عدد الجداول: " else "Tables: ") + tables.size +
            "\n" + (if (arabic) "العلاقات الموثقة: " else "Documented relationships: ") + relationCount +
            "\n\n" + (if (arabic) "الجداول الحالية:\n" else "Current tables:\n") +
            (tables.takeIf { it.isNotEmpty() }?.joinToString("\n") ?: (if (arabic) "لا توجد جداول بعد" else "No tables yet")) +
            "\n\n" + (if (arabic) "إضافة جدول تنشئ تعريفاً أولياً. تعديل المخطط يلغي اعتماده السابق تلقائياً.\nالعلاقات تحفظ كتوثيق منفصل حالياً ولا تدخل في SQL المولد بعد." else "Adding a table creates an initial definition. Any schema change automatically invalidates its previous approval.\nRelationships are stored as separate documentation and are not included in generated SQL yet.")
        val items = if (arabic) arrayOf("إضافة جدول وحقوله", "إدارة توثيق العلاقات", "عرض ملف المخطط") else arrayOf("Add table and columns", "Manage relationship documentation", "View schema file")
        AlertDialog.Builder(this)
            .setTitle(if (arabic) "مدير مخطط قاعدة البيانات" else "Database Schema Manager")
            .setMessage(summary)
            .setItems(items) { _, which ->
                when (which) {
                    0 -> showAddSchemaTableDialog(project)
                    1 -> showSchemaRelationshipsEditor(project)
                    2 -> showSchemaDocument(project)
                }
            }
            .setNegativeButton(if (arabic) "إغلاق" else "Close", null)
            .show()
    }

    private fun invalidateSchemaApproval(project: java.io.File) {
        val arabic = !husseinAiEnglish
        val statusFile = java.io.File(project, "DESIGN_REVIEW_STATUS.txt")
        val relative = "docs/DATABASE_SCHEMA_DRAFT.md"
        try {
            if (statusFile.isFile) {
                val retained = statusFile.readLines(Charsets.UTF_8)
                    .filter { it.substringBefore("|") != relative }
                    .toMutableList()
                retained.add(relative + "|DRAFT|" +
                    java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss", java.util.Locale.getDefault()).format(java.util.Date()))
                statusFile.writeText(retained.joinToString("\n") + "\n", Charsets.UTF_8)
            }
            java.io.File(project, "DESIGN_DECISIONS.md").appendText(
                "- " + java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss", java.util.Locale.getDefault()).format(java.util.Date()) +
                    " | " + (if (arabic) "إلغاء الاعتماد بسبب تعديل المخطط" else "Approval invalidated because schema changed") + "\n",
                Charsets.UTF_8
            )
        } catch (e: Exception) {
            throw IllegalStateException((if (arabic) "تعذر تحديث حالة الاعتماد: " else "Could not update approval status: ") + (e.message ?: ""))
        }
    }

    private fun showAddSchemaTableDialog(project: java.io.File) {
        val arabic = !husseinAiEnglish
        val nameInput = android.widget.EditText(this).apply {
            hint = if (arabic) "اسم الجدول مثال customers" else "Table name, e.g. customers"
            setSingleLine(true)
        }
        val columnsInput = android.widget.EditText(this).apply {
            hint = if (arabic) "حقل بكل سطر، مثال:\nid INTEGER PRIMARY KEY\nname TEXT NOT NULL\ncreated_at TIMESTAMP" else "One column per line, e.g.:\nid INTEGER PRIMARY KEY\nname TEXT NOT NULL\ncreated_at TIMESTAMP"
            minLines = 5
            gravity = android.view.Gravity.TOP or android.view.Gravity.START
            setHorizontallyScrolling(false)
        }
        val layout = android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.VERTICAL
            setPadding(24, 8, 24, 8)
            addView(nameInput, android.widget.LinearLayout.LayoutParams(-1, -2))
            addView(columnsInput, android.widget.LinearLayout.LayoutParams(-1, -2).apply { topMargin = 12 })
        }
        AlertDialog.Builder(this)
            .setTitle(if (arabic) "إضافة جدول جديد" else "Add a new table")
            .setView(layout)
            .setPositiveButton(if (arabic) "إضافة" else "Add", null)
            .setNegativeButton(if (arabic) "إلغاء" else "Cancel", null)
            .create().also { dialog ->
                dialog.setOnShowListener {
                    dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener {
                        try {
                            val tableName = nameInput.text.toString().trim()
                            if (!Regex("""[A-Za-z_][A-Za-z0-9_]*""").matches(tableName) ||
                                tableName.startsWith("project_entity_", true)) {
                                throw IllegalArgumentException(if (arabic) "اسم الجدول غير صالح. استخدم حروفاً إنجليزية وأرقاماً وشرطة سفلية، ولا تستخدم اسماً افتراضياً." else "Invalid table name. Use English letters, digits and underscores; placeholders are not allowed.")
                            }
                            val schema = java.io.File(project, "docs/DATABASE_SCHEMA_DRAFT.md")
                            val existing = schema.readText(Charsets.UTF_8)
                            val existingNames = Regex("""(?i)CREATE\s+TABLE\s+([A-Za-z_][A-Za-z0-9_]*)""")
                                .findAll(existing).map { it.groupValues[1].lowercase(java.util.Locale.ROOT) }.toSet()
                            if (tableName.lowercase(java.util.Locale.ROOT) in existingNames) {
                                throw IllegalArgumentException(if (arabic) "اسم الجدول موجود مسبقاً." else "That table name already exists.")
                            }
                            val columns = columnsInput.text.toString().lines().map { it.trim() }.filter { it.isNotEmpty() }
                            if (columns.isEmpty()) throw IllegalArgumentException(if (arabic) "أدخل حقلاً واحداً على الأقل." else "Enter at least one column.")
                            val seen = mutableSetOf<String>()
                            val safeColumns = columns.map { column ->
                                val match = Regex("""(?i)^([A-Za-z_][A-Za-z0-9_]*)\s+(TEXT|INTEGER|REAL|BOOLEAN|TIMESTAMP|DATE|NUMERIC)(?:\s+(NOT\s+NULL|PRIMARY\s+KEY|UNIQUE))*$""")
                                    .matchEntire(column) ?: throw IllegalArgumentException((if (arabic) "تعريف الحقل غير صالح: " else "Invalid column definition: ") + column)
                                val colName = match.groupValues[1]
                                if (!seen.add(colName.lowercase(java.util.Locale.ROOT))) throw IllegalArgumentException((if (arabic) "حقل مكرر: " else "Duplicate column: ") + colName)
                                column
                            }
                            val block = buildString {
                                append("\n## " + tableName + "\n\nSQL DRAFT:\n")
                                append("CREATE TABLE " + tableName + " (\n")
                                append(safeColumns.joinToString(",\n") { "  " + it })
                                append("\n);\n\n")
                            }
                            invalidateSchemaApproval(project)
                            schema.appendText(block, Charsets.UTF_8)
                            dialog.dismiss()
                            android.widget.Toast.makeText(this,
                                if (arabic) "تمت إضافة الجدول. يجب مراجعة المخطط واعتماده من جديد." else "Table added. Review and re-approve the schema.",
                                android.widget.Toast.LENGTH_LONG).show()
                            showSchemaManager(project)
                        } catch (e: Exception) {
                            android.widget.Toast.makeText(this, e.message ?: "Invalid schema input", android.widget.Toast.LENGTH_LONG).show()
                        }
                    }
                }
                dialog.show()
            }
    }

    private fun showSchemaRelationshipsEditor(project: java.io.File) {
        val arabic = !husseinAiEnglish
        val file = java.io.File(project, "docs/RELATIONSHIPS_DRAFT.md")
        val editor = android.widget.EditText(this).apply {
            setText(if (file.isFile) file.readText(Charsets.UTF_8) else
                if (arabic) "# مسودة العلاقات\n\nاكتب علاقة بكل سطر بالصيغة:\norders.customer_id -> customers.id\n\nهذا توثيق مبدئي فقط." else
                "# Relationship Draft\n\nWrite one relationship per line:\norders.customer_id -> customers.id\n\nThis is documentation only.")
            minLines = 8
            gravity = android.view.Gravity.TOP or android.view.Gravity.START
            setHorizontallyScrolling(false)
        }
        val scroll = android.widget.ScrollView(this).apply { addView(editor) }
        AlertDialog.Builder(this)
            .setTitle(if (arabic) "توثيق علاقات الجداول" else "Document table relationships")
            .setView(scroll)
            .setPositiveButton(if (arabic) "حفظ التوثيق" else "Save documentation") { _, _ ->
                try {
                    val schemaText = java.io.File(project, "docs/DATABASE_SCHEMA_DRAFT.md").readText(Charsets.UTF_8)
                    val tables = Regex("""(?is)CREATE\s+TABLE\s+([A-Za-z_][A-Za-z0-9_]*)\s*\((.*?)\)\s*;""")
                        .findAll(schemaText).associate { it.groupValues[1].lowercase(java.util.Locale.ROOT) to it.groupValues[2] }
                    val lines = editor.text.toString().lines().map { it.trim() }.filter { it.isNotEmpty() && !it.startsWith("#") }
                    val relationPattern = Regex("""^([A-Za-z_][A-Za-z0-9_]*)\.([A-Za-z_][A-Za-z0-9_]*)\s*->\s*([A-Za-z_][A-Za-z0-9_]*)\.([A-Za-z_][A-Za-z0-9_]*)$""")
                    lines.forEach { line ->
                        val m = relationPattern.matchEntire(line) ?: throw IllegalArgumentException((if (arabic) "صيغة العلاقة غير صحيحة: " else "Invalid relationship format: ") + line)
                        val fromTable = tables[m.groupValues[1].lowercase(java.util.Locale.ROOT)]
                            ?: throw IllegalArgumentException((if (arabic) "الجدول غير موجود: " else "Unknown table: ") + m.groupValues[1])
                        val toTable = tables[m.groupValues[3].lowercase(java.util.Locale.ROOT)]
                            ?: throw IllegalArgumentException((if (arabic) "الجدول غير موجود: " else "Unknown table: ") + m.groupValues[3])
                        fun hasColumn(defs: String, column: String): Boolean =
                            Regex("""(?i)(?:^|,)\s*""" + Regex.escape(column) + """\s+(TEXT|INTEGER|REAL|BOOLEAN|TIMESTAMP|DATE|NUMERIC)\b""")
                                .containsMatchIn(defs)
                        if (!hasColumn(fromTable, m.groupValues[2])) throw IllegalArgumentException((if (arabic) "حقل المصدر غير موجود: " else "Unknown source column: ") + m.groupValues[1] + "." + m.groupValues[2])
                        if (!hasColumn(toTable, m.groupValues[4])) throw IllegalArgumentException((if (arabic) "حقل الهدف غير موجود: " else "Unknown target column: ") + m.groupValues[3] + "." + m.groupValues[4])
                    }
                    file.parentFile?.mkdirs()
                    file.writeText((if (arabic) "# مسودة علاقات الجداول\n\n" else "# Table Relationships Draft\n\n") +
                        lines.joinToString("\n") + "\n\n" +
                        (if (arabic) "ملاحظة: العلاقات موثقة ومتحقق من أسماء جداولها وحقولها، لكنها لا تُضاف إلى SQL المولد في هذا الإصدار.\n" else "Note: relationship names are validated and documented, but are not included in generated SQL in this release.\n"),
                        Charsets.UTF_8)
                    android.widget.Toast.makeText(this,
                        if (arabic) "تم حفظ العلاقات بعد التحقق من الجداول والحقول." else "Relationships saved after table and column validation.",
                        android.widget.Toast.LENGTH_LONG).show()
                    showSchemaManager(project)
                } catch (e: Exception) {
                    android.widget.Toast.makeText(this,
                        (if (arabic) "لم يتم حفظ العلاقات: " else "Relationships not saved: ") + (e.message ?: ""),
                        android.widget.Toast.LENGTH_LONG).show()
                }
            }
            .setNegativeButton(if (arabic) "إلغاء" else "Cancel", null)
            .show()
    }

    private fun showSchemaDocument(project: java.io.File) {
        val arabic = !husseinAiEnglish
        val file = java.io.File(project, "docs/DATABASE_SCHEMA_DRAFT.md")
        val view = android.widget.TextView(this).apply {
            text = try { file.readText(Charsets.UTF_8) } catch (_: Exception) { "" }
            textSize = 13f
            typeface = android.graphics.Typeface.MONOSPACE
            setTextColor(android.graphics.Color.WHITE)
            setPadding(18, 14, 18, 14)
        }
        val scroll = android.widget.ScrollView(this).apply { addView(view) }
        AlertDialog.Builder(this)
            .setTitle(if (arabic) "مخطط قاعدة البيانات" else "Database schema")
            .setView(scroll)
            .setPositiveButton(if (arabic) "رجوع" else "Back") { _, _ -> showSchemaManager(project) }
            .show()
    }

'''
src = src.replace(marker, methods + marker, 1)
main.write_text(src, encoding="utf-8")
print("Added schema manager with table builder and validated relationship documentation")
