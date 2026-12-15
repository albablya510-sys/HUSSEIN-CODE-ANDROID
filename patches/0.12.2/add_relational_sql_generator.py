from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")
old_click = "setOnClickListener { showSqlDraftProjectChooser() }"
if src.count(old_click) != 1:
    raise SystemExit("Could not uniquely locate SQL generator button")
src = src.replace(old_click, "setOnClickListener { showSqlDraftProjectChooserV2() }", 1)
review_anchor = '"docs/DATABASE_SCHEMA_DRAFT.md", "docs/USER_FLOWS.md", "README.md"'
if src.count(review_anchor) != 1:
    raise SystemExit("Could not locate design review document list")
src = src.replace(review_anchor, '"docs/DATABASE_SCHEMA_DRAFT.md", "docs/RELATIONSHIPS_DRAFT.md", "docs/USER_FLOWS.md", "README.md"', 1)
marker = "    private fun looksLikeWebProject(source: String): Boolean {"
if src.count(marker) != 1:
    raise SystemExit("Could not uniquely locate SQL v2 insertion point")
methods = r'''
    private fun splitSqlDefinitionsV2(input: String): List<String> {
        val result = mutableListOf<String>()
        val current = StringBuilder()
        var depth = 0
        var quote: Char? = null
        var i = 0
        while (i < input.length) {
            val c = input[i]
            if (quote != null) {
                current.append(c)
                if (c == quote) {
                    if (i + 1 < input.length && input[i + 1] == quote) { current.append(input[i + 1]); i++ }
                    else quote = null
                }
            } else {
                when {
                    c == '\'' || c == '"' -> { quote = c; current.append(c) }
                    c == '(' -> { depth++; current.append(c) }
                    c == ')' -> { depth--; if (depth < 0) throw IllegalArgumentException("Unbalanced SQL parentheses"); current.append(c) }
                    c == ',' && depth == 0 -> { result.add(current.toString().trim()); current.setLength(0) }
                    else -> current.append(c)
                }
            }
            i++
        }
        if (quote != null || depth != 0) throw IllegalArgumentException("Unclosed SQL quote or parentheses")
        if (current.toString().trim().isNotEmpty()) result.add(current.toString().trim())
        return result
    }

    private fun showSqlDraftProjectChooserV2() {
        val arabic = !husseinAiEnglish
        val projects = projectsRoot().listFiles()?.filter { project ->
            if (!project.isDirectory) return@filter false
            val status = java.io.File(project, "DESIGN_REVIEW_STATUS.txt")
            if (!java.io.File(project, "docs/DATABASE_SCHEMA_DRAFT.md").isFile || !status.isFile) return@filter false
            status.readLines(Charsets.UTF_8).any { line ->
                val p = line.split("|", limit = 3)
                p.size >= 2 && p[0] == "docs/DATABASE_SCHEMA_DRAFT.md" && p[1] == "APPROVED"
            }
        }?.sortedBy { it.name.lowercase() } ?: emptyList()
        if (projects.isEmpty()) {
            android.widget.Toast.makeText(this,
                if (arabic) "لا توجد مسودة مخطط معتمدة. راجع واعتمد المخطط أولاً." else "No approved schema draft. Review and approve it first.",
                android.widget.Toast.LENGTH_LONG).show()
            return
        }
        AlertDialog.Builder(this)
            .setTitle(if (arabic) "اختر مشروعاً لتوليد SQL المترابط" else "Choose project for relational SQL")
            .setItems(projects.map { "▤ " + it.name }.toTypedArray()) { _, index -> previewGeneratedRelationalSql(projects[index]) }
            .setNegativeButton(if (arabic) "إغلاق" else "Close", null).show()
    }

    private fun previewGeneratedRelationalSql(project: java.io.File) {
        val arabic = !husseinAiEnglish
        try {
            val schemaFile = java.io.File(project, "docs/DATABASE_SCHEMA_DRAFT.md")
            val relationFile = java.io.File(project, "docs/RELATIONSHIPS_DRAFT.md")
            val statusFile = java.io.File(project, "DESIGN_REVIEW_STATUS.txt")
            fun isApproved(path: String): Boolean = statusFile.isFile && statusFile.readLines(Charsets.UTF_8).any { line ->
                val p = line.split("|", limit = 3); p.size >= 2 && p[0] == path && p[1] == "APPROVED"
            }
            if (!isApproved("docs/DATABASE_SCHEMA_DRAFT.md"))
                throw IllegalStateException(if (arabic) "اعتماد مخطط قاعدة البيانات مطلوب." else "Database schema approval is required.")
            val relationText = if (relationFile.isFile) relationFile.readText(Charsets.UTF_8) else ""
            val relationshipLines = relationText.lines().map { it.trim() }
                .filter { it.isNotEmpty() && !it.startsWith("#") && !it.startsWith("Note:", true) && !it.startsWith("ملاحظة:") }
            if (relationshipLines.isNotEmpty() && !isApproved("docs/RELATIONSHIPS_DRAFT.md"))
                throw IllegalStateException(if (arabic) "اعتمد ملف العلاقات من مركز مراجعة التصاميم قبل توليد SQL." else "Approve RELATIONSHIPS_DRAFT.md in Design Review before SQL generation.")

            val source = schemaFile.readText(Charsets.UTF_8)
            val tableRegex = Regex("""(?is)CREATE\s+TABLE\s+([A-Za-z_][A-Za-z0-9_]*)\s*\((.*?)\)\s*;""")
            val matches = tableRegex.findAll(source).toList()
            val declared = Regex("""(?i)CREATE\s+TABLE\b""").findAll(source).count()
            if (matches.isEmpty() || matches.size != declared)
                throw IllegalArgumentException(if (arabic) "تعليمات CREATE TABLE غير مكتملة أو غير صحيحة." else "Incomplete or invalid CREATE TABLE statements.")
            data class TableDef(val name: String, val columns: MutableMap<String, String>, val definitions: MutableList<String>)
            val tables = linkedMapOf<String, TableDef>()
            val colPattern = Regex("""(?i)^([A-Za-z_][A-Za-z0-9_]*)\s+(TEXT|INTEGER|REAL|BOOLEAN|TIMESTAMP|DATE|NUMERIC)\b(.*)$""")
            matches.forEach { match ->
                val name = match.groupValues[1]
                val key = name.lowercase(java.util.Locale.ROOT)
                if (name.startsWith("project_entity_", true)) throw IllegalArgumentException("Placeholder table name: " + name)
                if (tables.containsKey(key)) throw IllegalArgumentException("Duplicate table: " + name)
                val defs = splitSqlDefinitionsV2(match.groupValues[2])
                if (defs.isEmpty()) throw IllegalArgumentException("Empty table: " + name)
                val columns = linkedMapOf<String, String>()
                defs.forEach { def ->
                    val cm = colPattern.matchEntire(def) ?: throw IllegalArgumentException((if (arabic) "تعريف حقل غير مدعوم: " else "Unsupported column definition: ") + def)
                    val colName = cm.groupValues[1]
                    val colKey = colName.lowercase(java.util.Locale.ROOT)
                    if (columns.containsKey(colKey)) throw IllegalArgumentException("Duplicate column: " + name + "." + colName)
                    val modifiers = cm.groupValues[3].trim()
                    if (modifiers.isNotEmpty() && !Regex("""(?i)^(?:(?:NOT\s+NULL|PRIMARY\s+KEY|UNIQUE)\s*)*$""").matches(modifiers))
                        throw IllegalArgumentException("Unsupported column constraint: " + def)
                    columns[colKey] = def
                }
                tables[key] = TableDef(name, columns, defs.toMutableList())
            }

            val relationPattern = Regex("""^([A-Za-z_][A-Za-z0-9_]*)\.([A-Za-z_][A-Za-z0-9_]*)\s*->\s*([A-Za-z_][A-Za-z0-9_]*)\.([A-Za-z_][A-Za-z0-9_]*)(?:\s*\|\s*(MANY_TO_ONE|ONE_TO_ONE))?$""", RegexOption.IGNORE_CASE)
            val indexPattern = Regex("""^INDEX\s+([A-Za-z_][A-Za-z0-9_]*)\.([A-Za-z_][A-Za-z0-9_]*)$""", RegexOption.IGNORE_CASE)
            val foreignKeys = mutableMapOf<String, MutableList<String>>()
            val oneToOne = mutableMapOf<String, MutableSet<String>>()
            val indexes = mutableMapOf<String, MutableSet<String>>()
            val seenRelations = mutableSetOf<String>()
            relationshipLines.forEach { line ->
                val ix = indexPattern.matchEntire(line)
                if (ix != null) {
                    val table = tables[ix.groupValues[1].lowercase(java.util.Locale.ROOT)] ?: throw IllegalArgumentException("Unknown index table: " + ix.groupValues[1])
                    val col = ix.groupValues[2]
                    if (!table.columns.containsKey(col.lowercase(java.util.Locale.ROOT))) throw IllegalArgumentException("Unknown index column: " + table.name + "." + col)
                    indexes.getOrPut(table.name) { linkedSetOf() }.add(col)
                } else {
                    val rm = relationPattern.matchEntire(line) ?: throw IllegalArgumentException((if (arabic) "صيغة علاقة أو فهرس غير صحيحة: " else "Invalid relationship or index: ") + line)
                    val fromName = rm.groupValues[1]; val fromCol = rm.groupValues[2]
                    val toName = rm.groupValues[3]; val toCol = rm.groupValues[4]
                    val from = tables[fromName.lowercase(java.util.Locale.ROOT)] ?: throw IllegalArgumentException("Unknown source table: " + fromName)
                    val to = tables[toName.lowercase(java.util.Locale.ROOT)] ?: throw IllegalArgumentException("Unknown referenced table: " + toName)
                    if (!from.columns.containsKey(fromCol.lowercase(java.util.Locale.ROOT))) throw IllegalArgumentException("Unknown foreign-key column: " + from.name + "." + fromCol)
                    val targetDef = to.columns[toCol.lowercase(java.util.Locale.ROOT)] ?: throw IllegalArgumentException("Unknown referenced column: " + to.name + "." + toCol)
                    if (!Regex("""(?i)\b(PRIMARY\s+KEY|UNIQUE)\b""").containsMatchIn(targetDef))
                        throw IllegalArgumentException("Referenced column must be PRIMARY KEY or UNIQUE: " + to.name + "." + toCol)
                    val relKey = from.name.lowercase(java.util.Locale.ROOT) + "." + fromCol.lowercase(java.util.Locale.ROOT) + "->" + to.name.lowercase(java.util.Locale.ROOT) + "." + toCol.lowercase(java.util.Locale.ROOT)
                    if (!seenRelations.add(relKey)) throw IllegalArgumentException("Duplicate relationship: " + line)
                    foreignKeys.getOrPut(from.name) { mutableListOf() }.add("FOREIGN KEY (" + fromCol + ") REFERENCES " + to.name + "(" + toCol + ")")
                    if (rm.groupValues[5].equals("ONE_TO_ONE", true)) oneToOne.getOrPut(from.name) { linkedSetOf() }.add(fromCol)
                }
            }

            val statementByKey = linkedMapOf<String, String>()
            tables.forEach { (key, table) ->
                val defs = table.definitions.toMutableList()
                oneToOne[table.name]?.forEach { col ->
                    if (!Regex("""(?i)\bUNIQUE\b""").containsMatchIn(table.columns[col.lowercase(java.util.Locale.ROOT)] ?: "")) defs.add("UNIQUE (" + col + ")")
                }
                foreignKeys[table.name]?.let { defs.addAll(it) }
                statementByKey[key] = "CREATE TABLE IF NOT EXISTS " + table.name + " (\n    " + defs.joinToString(",\n    ") + "\n);"
            }
            val dependencies = tables.keys.associateWith { linkedSetOf<String>() }.toMutableMap()
            foreignKeys.forEach { (from, constraints) ->
                constraints.forEach { constraint ->
                    val target = Regex("""(?i)REFERENCES\s+([A-Za-z_][A-Za-z0-9_]*)""").find(constraint)?.groupValues?.get(1)
                    if (target != null && target.lowercase(java.util.Locale.ROOT) != from.lowercase(java.util.Locale.ROOT))
                        dependencies[from.lowercase(java.util.Locale.ROOT)]?.add(target.lowercase(java.util.Locale.ROOT))
                }
            }
            val ordered = mutableListOf<String>()
            val temporary = mutableSetOf<String>()
            val permanent = mutableSetOf<String>()
            fun visit(node: String) {
                if (node in permanent) return
                if (!temporary.add(node)) throw IllegalArgumentException(if (arabic) "توجد دورة اعتماد بين الجداول؛ اكسر الدورة قبل توليد الترحيل." else "Cyclic table dependency; break the cycle before generating this migration.")
                dependencies[node].orEmpty().forEach { visit(it) }
                temporary.remove(node); permanent.add(node); ordered.add(node)
            }
            tables.keys.forEach { visit(it) }
            val migration = buildString {
                append("-- HUSSEIN CODE relational SQL migration draft\n")
                append("-- Project: " + project.name.replace("\n", " ") + "\n")
                append("-- Review required. This file is NOT executed by the app.\n")
                append("-- SQLite-compatible tables, foreign keys and indexes.\n")
                append("-- source.column -> target.key | MANY_TO_ONE or ONE_TO_ONE\n")
                append("-- Many-to-many: create a junction table with two MANY_TO_ONE relationships.\n\n")
                append("PRAGMA foreign_keys = ON;\nBEGIN TRANSACTION;\n\n")
                ordered.forEach { append(statementByKey[it] + "\n\n") }
                indexes.forEach { (table, cols) -> cols.forEach { col ->
                    append("CREATE INDEX IF NOT EXISTS idx_" + table + "_" + col + " ON " + table + "(" + col + ");\n")
                } }
                append("\nCOMMIT;\n")
            }
            val preview = android.widget.TextView(this).apply {
                text = migration; textSize = 13f; typeface = android.graphics.Typeface.MONOSPACE
                setTextColor(android.graphics.Color.WHITE); setPadding(18, 14, 18, 14)
            }
            val scroll = android.widget.ScrollView(this).apply { addView(preview) }
            AlertDialog.Builder(this).setTitle(if (arabic) "معاينة SQL المترابط" else "Relational SQL preview")
                .setView(scroll)
                .setPositiveButton(if (arabic) "حفظ المسودة فقط" else "Save draft only") { _, _ ->
                    try {
                        val dir = java.io.File(project, "database/migrations")
                        if (!dir.exists() && !dir.mkdirs()) throw IllegalStateException("Could not create migrations directory")
                        val output = java.io.File(dir, "001_initial_schema.sql")
                        if (output.exists()) throw IllegalStateException(if (arabic) "ملف الترحيل موجود مسبقاً؛ لن يتم استبداله." else "Migration file already exists; it will not be overwritten.")
                        output.writeText(migration, Charsets.UTF_8)
                        android.widget.Toast.makeText(this, if (arabic) "تم حفظ المسودة دون تنفيذ SQL." else "Draft saved; SQL was not executed.", android.widget.Toast.LENGTH_LONG).show()
                    } catch (e: Exception) {
                        android.widget.Toast.makeText(this, (if (arabic) "تعذر الحفظ: " else "Save failed: ") + (e.message ?: ""), android.widget.Toast.LENGTH_LONG).show()
                    }
                }
                .setNegativeButton(if (arabic) "إلغاء" else "Cancel", null).show()
        } catch (e: Exception) {
            android.widget.Toast.makeText(this, (if (arabic) "توقف توليد SQL: " else "SQL generation stopped: ") + (e.message ?: ""), android.widget.Toast.LENGTH_LONG).show()
        }
    }

'''
src = src.replace(marker, methods + marker, 1)
main.write_text(src, encoding="utf-8")
print("Added relational SQL draft generation with foreign keys, cardinality, indexes and dependency ordering")
