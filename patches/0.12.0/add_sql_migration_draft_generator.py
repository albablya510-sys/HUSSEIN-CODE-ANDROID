from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")

anchor = '''        content.addView(designReviewButton, android.widget.LinearLayout.LayoutParams(-1, -2))'''
if src.count(anchor) != 1:
    raise SystemExit("Could not uniquely locate design review button")
button = r'''
        val sqlDraftButton = Button(this).apply {
            text = if (husseinAiEnglish) "Generate SQL migration draft" else "توليد مسودة SQL لقاعدة البيانات"
            isAllCaps = false
            setOnClickListener { showSqlDraftProjectChooser() }
        }
        content.addView(sqlDraftButton, android.widget.LinearLayout.LayoutParams(-1, -2))
'''
src = src.replace(anchor, anchor + "\n" + button.rstrip(), 1)

marker = "    private fun looksLikeWebProject(source: String): Boolean {"
if src.count(marker) != 1:
    raise SystemExit("Could not uniquely locate SQL generator insertion point")

methods = r'''
    private fun showSqlDraftProjectChooser() {
        val arabic = !husseinAiEnglish
        val projects = projectsRoot().listFiles()
            ?.filter { project ->
                if (!project.isDirectory) return@filter false
                val schema = java.io.File(project, "docs/DATABASE_SCHEMA_DRAFT.md")
                val status = java.io.File(project, "DESIGN_REVIEW_STATUS.txt")
                if (!schema.isFile || !status.isFile) return@filter false
                status.readLines(Charsets.UTF_8).any { line ->
                    val parts = line.split("|", limit = 3)
                    parts.size >= 2 && parts[0] == "docs/DATABASE_SCHEMA_DRAFT.md" && parts[1] == "APPROVED"
                }
            }
            ?.sortedBy { it.name.lowercase() } ?: emptyList()
        if (projects.isEmpty()) {
            android.widget.Toast.makeText(this,
                if (arabic) "لا توجد مسودة مخطط قاعدة بيانات معتمدة. راجع DATABASE_SCHEMA_DRAFT.md واعتمدها أولاً." else "No approved database schema draft. Review and approve DATABASE_SCHEMA_DRAFT.md first.",
                android.widget.Toast.LENGTH_LONG).show()
            return
        }
        AlertDialog.Builder(this)
            .setTitle(if (arabic) "اختر مشروعاً لتوليد SQL" else "Choose a project for SQL generation")
            .setItems(projects.map { "✓ " + it.name }.toTypedArray()) { _, index ->
                previewGeneratedSqlDraft(projects[index])
            }
            .setNegativeButton(if (arabic) "إغلاق" else "Close", null)
            .show()
    }

    private fun previewGeneratedSqlDraft(project: java.io.File) {
        val arabic = !husseinAiEnglish
        try {
            val schemaFile = java.io.File(project, "docs/DATABASE_SCHEMA_DRAFT.md")
            val statusFile = java.io.File(project, "DESIGN_REVIEW_STATUS.txt")
            val approved = statusFile.isFile && statusFile.readLines(Charsets.UTF_8).any { line ->
                val parts = line.split("|", limit = 3)
                parts.size >= 2 && parts[0] == "docs/DATABASE_SCHEMA_DRAFT.md" && parts[1] == "APPROVED"
            }
            if (!approved) throw IllegalStateException(if (arabic) "يجب اعتماد مخطط قاعدة البيانات أولاً." else "The database schema must be approved first.")

            val source = schemaFile.readText(Charsets.UTF_8)
            val createRegex = Regex("""(?is)CREATE\s+TABLE\s+([A-Za-z_][A-Za-z0-9_]*)\s*\((.*?)\)\s*;""")
            val matches = createRegex.findAll(source).toList()
            val declaredCount = Regex("""(?i)CREATE\s+TABLE\b""").findAll(source).count()
            if (matches.isEmpty() || matches.size != declaredCount) {
                throw IllegalArgumentException(if (arabic) "لم يتم العثور على تعليمات CREATE TABLE صحيحة بالكامل." else "No complete and valid CREATE TABLE statements were found.")
            }

            val tableNames = mutableSetOf<String>()
            val statements = matches.map { match ->
                val table = match.groupValues[1]
                if (!tableNames.add(table.lowercase(java.util.Locale.ROOT))) {
                    throw IllegalArgumentException((if (arabic) "اسم جدول مكرر: " else "Duplicate table name: ") + table)
                }
                if (table.startsWith("project_entity_", true)) {
                    throw IllegalArgumentException(if (arabic) "ما زال اسم كيان افتراضي موجوداً. عدّل المخطط واستبدل project_entity قبل الاعتماد." else "A placeholder entity name remains. Replace project_entity before approval.")
                }
                val definitions = match.groupValues[2].split(",").map { it.trim() }.filter { it.isNotEmpty() }
                if (definitions.isEmpty()) throw IllegalArgumentException("Empty table: " + table)
                val columnNames = mutableSetOf<String>()
                val safeDefinitions = definitions.map { definition ->
                    val column = Regex("""(?i)^([A-Za-z_][A-Za-z0-9_]*)\s+(TEXT|INTEGER|REAL|BOOLEAN|TIMESTAMP|DATE|NUMERIC)(?:\s+(NOT\s+NULL|PRIMARY\s+KEY|UNIQUE))*$""")
                        .matchEntire(definition)
                        ?: throw IllegalArgumentException((if (arabic) "تعريف حقل غير مدعوم أو غير آمن: " else "Unsupported or unsafe column definition: ") + definition)
                    val columnName = column.groupValues[1]
                    if (!columnNames.add(columnName.lowercase(java.util.Locale.ROOT))) {
                        throw IllegalArgumentException((if (arabic) "حقل مكرر في الجدول " else "Duplicate column in table ") + table + ": " + columnName)
                    }
                    definition
                }
                "CREATE TABLE IF NOT EXISTS " + table + " (\n    " + safeDefinitions.joinToString(",\n    ") + "\n);"
            }

            val migration = buildString {
                append("-- HUSSEIN CODE generated SQL migration draft\n")
                append("-- Project: " + project.name.replace("\n", " ") + "\n")
                append("-- Review required. This file is NOT executed by the app.\n")
                append("-- SQLite-compatible CREATE TABLE statements only.\n\n")
                append("BEGIN TRANSACTION;\n\n")
                statements.forEach { append(it + "\n\n") }
                append("COMMIT;\n")
            }
            val preview = android.widget.TextView(this).apply {
                text = migration
                textSize = 13f
                typeface = android.graphics.Typeface.MONOSPACE
                setTextColor(android.graphics.Color.WHITE)
                setPadding(18, 14, 18, 14)
            }
            val scroll = android.widget.ScrollView(this).apply { addView(preview) }
            AlertDialog.Builder(this)
                .setTitle(if (arabic) "معاينة مسودة SQL" else "SQL draft preview")
                .setView(scroll)
                .setPositiveButton(if (arabic) "حفظ الملف فقط" else "Save file only") { _, _ ->
                    try {
                        val migrationDir = java.io.File(project, "database/migrations")
                        if (!migrationDir.exists() && !migrationDir.mkdirs()) {
                            throw IllegalStateException("Could not create migration directory")
                        }
                        val output = java.io.File(migrationDir, "001_initial_schema.sql")
                        if (output.exists()) {
                            throw IllegalStateException(if (arabic) "الملف موجود مسبقاً؛ غيّره أو انقله يدوياً قبل إنشاء نسخة جديدة حتى لا نفقد تعديلاتك." else "The file already exists. Rename or move it before generating another copy to protect your edits.")
                        }
                        output.writeText(migration, Charsets.UTF_8)
                        android.widget.Toast.makeText(this,
                            if (arabic) "تم حفظ مسودة SQL دون تنفيذها: database/migrations/001_initial_schema.sql" else "SQL draft saved without execution: database/migrations/001_initial_schema.sql",
                            android.widget.Toast.LENGTH_LONG).show()
                    } catch (e: Exception) {
                        android.widget.Toast.makeText(this,
                            (if (arabic) "تعذر حفظ SQL: " else "Could not save SQL: ") + (e.message ?: ""),
                            android.widget.Toast.LENGTH_LONG).show()
                    }
                }
                .setNegativeButton(if (arabic) "إلغاء" else "Cancel", null)
                .show()
        } catch (e: Exception) {
            android.widget.Toast.makeText(this,
                (if (arabic) "لم يتم توليد SQL: " else "SQL generation stopped: ") + (e.message ?: ""),
                android.widget.Toast.LENGTH_LONG).show()
        }
    }

'''
src = src.replace(marker, methods + marker, 1)
main.write_text(src, encoding="utf-8")
print("Added approval-gated, non-executing SQL migration draft generator")
