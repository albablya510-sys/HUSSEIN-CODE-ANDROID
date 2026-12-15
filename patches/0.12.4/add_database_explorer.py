from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")

anchor = '''        content.addView(sqlSandboxButton, android.widget.LinearLayout.LayoutParams(-1, -2))'''
if src.count(anchor) != 1:
    raise SystemExit("Could not uniquely locate SQL sandbox button")
button = r'''
        val databaseExplorerButton = Button(this).apply {
            text = if (husseinAiEnglish) "Database explorer (sandbox)" else "مستكشف قاعدة البيانات (التجريبية)"
            isAllCaps = false
            setOnClickListener { showSandboxDatabaseExplorer() }
        }
        content.addView(databaseExplorerButton, android.widget.LinearLayout.LayoutParams(-1, -2))
'''
src = src.replace(anchor, anchor + "\n" + button.rstrip(), 1)

marker = "    private fun looksLikeWebProject(source: String): Boolean {"
if src.count(marker) != 1:
    raise SystemExit("Could not uniquely locate database explorer insertion point")

methods = r"""
    private fun sqlQuoteIdentifier(value: String): String =
        "\"" + value.replace("\"", "\"\"") + "\""

    private fun showSandboxDatabaseExplorer() {
        val arabic = !husseinAiEnglish
        try {
            val db = getHusseinSqlSandboxDb()
            val tables = mutableListOf<String>()
            db.rawQuery("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name", null).use { cursor ->
                while (cursor.moveToNext()) tables.add(cursor.getString(0))
            }
            if (tables.isEmpty()) {
                android.widget.Toast.makeText(this,
                    if (arabic) "قاعدة التجربة فارغة. أنشئ جدولاً من مختبر SQL أولاً." else "Sandbox is empty. Create a table in the SQL lab first.",
                    android.widget.Toast.LENGTH_LONG).show()
                return
            }
            AlertDialog.Builder(this)
                .setTitle(if (arabic) "جداول قاعدة التجربة" else "Sandbox tables")
                .setItems(tables.toTypedArray()) { _, index -> showSandboxTable(tables[index]) }
                .setNegativeButton(if (arabic) "إغلاق" else "Close", null)
                .show()
        } catch (e: Exception) {
            android.widget.Toast.makeText(this, (if (arabic) "تعذر فتح المستكشف: " else "Explorer failed: ") + (e.message ?: ""), android.widget.Toast.LENGTH_LONG).show()
        }
    }

    private data class SandboxColumn(val name: String, val type: String, val notNull: Boolean, val primaryKey: Boolean)

    private fun readSandboxColumns(table: String): List<SandboxColumn> {
        val result = mutableListOf<SandboxColumn>()
        getHusseinSqlSandboxDb().rawQuery("PRAGMA table_info(" + sqlQuoteIdentifier(table) + ")", null).use { cursor ->
            while (cursor.moveToNext()) {
                result.add(SandboxColumn(
                    cursor.getString(cursor.getColumnIndexOrThrow("name")),
                    cursor.getString(cursor.getColumnIndexOrThrow("type")) ?: "",
                    cursor.getInt(cursor.getColumnIndexOrThrow("notnull")) == 1,
                    cursor.getInt(cursor.getColumnIndexOrThrow("pk")) > 0
                ))
            }
        }
        return result
    }

    private fun showSandboxTable(table: String) {
        val arabic = !husseinAiEnglish
        try {
            val db = getHusseinSqlSandboxDb()
            val columns = readSandboxColumns(table)
            val rows = mutableListOf<List<String>>()
            var rowIdAvailable = true
            try {
                db.rawQuery("SELECT rowid, * FROM " + sqlQuoteIdentifier(table) + " LIMIT 100", null).use { cursor ->
                    while (cursor.moveToNext()) {
                        val values = mutableListOf<String>()
                        for (i in 1 until cursor.columnCount) {
                            values.add(if (cursor.isNull(i)) "NULL" else (cursor.getString(i) ?: "").replace("\n", " "))
                        }
                        rows.add(listOf(cursor.getString(0)) + values)
                    }
                }
            } catch (_: Exception) {
                rowIdAvailable = false
                db.rawQuery("SELECT * FROM " + sqlQuoteIdentifier(table) + " LIMIT 100", null).use { cursor ->
                    while (cursor.moveToNext()) {
                        rows.add((0 until cursor.columnCount).map { i ->
                            if (cursor.isNull(i)) "NULL" else (cursor.getString(i) ?: "").replace("\n", " ")
                        })
                    }
                }
            }
            val report = buildString {
                append(if (arabic) "الجدول: " else "Table: ").append(table).append('\n')
                append(if (arabic) "الأعمدة:\n" else "Columns:\n")
                columns.forEach { col ->
                    append("• ").append(col.name).append(" : ").append(col.type.ifBlank { "UNDECLARED" })
                    if (col.primaryKey) append(" [PK]")
                    if (col.notNull) append(" [NOT NULL]")
                    append('\n')
                }
                append("\n").append(if (arabic) "الصفوف (حتى 100):\n" else "Rows (up to 100):\n")
                if (rows.isEmpty()) append(if (arabic) "لا توجد بيانات." else "No data.")
                rows.forEachIndexed { index, values ->
                    append("\n#").append(index + 1).append('\n')
                    val offset = if (rowIdAvailable) 1 else 0
                    columns.forEachIndexed { ci, col ->
                        append(col.name).append(" = ").append(values.getOrNull(ci + offset) ?: "NULL").append('\n')
                    }
                }
            }
            val view = android.widget.TextView(this).apply {
                text = report
                textSize = 13f
                typeface = android.graphics.Typeface.MONOSPACE
                setTextColor(android.graphics.Color.WHITE)
                setPadding(18, 14, 18, 14)
            }
            val scroll = android.widget.ScrollView(this).apply { addView(view) }
            val dialog = AlertDialog.Builder(this)
                .setTitle(if (arabic) "مستكشف الجدول" else "Table explorer")
                .setView(scroll)
                .setPositiveButton(if (arabic) "إضافة صف" else "Insert row", null)
                .setNeutralButton(if (arabic) "تحديث" else "Refresh", null)
                .setNegativeButton(if (arabic) "رجوع" else "Back", null)
                .create()
            dialog.setOnShowListener {
                dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener { showSandboxInsertRow(table, columns) }
                dialog.getButton(AlertDialog.BUTTON_NEUTRAL).setOnClickListener {
                    dialog.dismiss()
                    showSandboxTable(table)
                }
                dialog.getButton(AlertDialog.BUTTON_NEGATIVE).setOnClickListener {
                    dialog.dismiss()
                    showSandboxDatabaseExplorer()
                }
            }
            dialog.show()
        } catch (e: Exception) {
            android.widget.Toast.makeText(this, (if (arabic) "تعذر عرض الجدول: " else "Could not display table: ") + (e.message ?: ""), android.widget.Toast.LENGTH_LONG).show()
        }
    }

    private fun showSandboxInsertRow(table: String, columns: List<SandboxColumn>) {
        val arabic = !husseinAiEnglish
        val editable = columns.filterNot { it.primaryKey && it.type.equals("INTEGER", true) }
        if (editable.isEmpty()) {
            android.widget.Toast.makeText(this, if (arabic) "لا توجد حقول قابلة للإدخال." else "No insertable columns.", android.widget.Toast.LENGTH_SHORT).show()
            return
        }
        val fields = mutableListOf<Pair<SandboxColumn, android.widget.EditText>>()
        val layout = android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.VERTICAL
            setPadding(22, 8, 22, 8)
        }
        editable.forEach { column ->
            val label = android.widget.TextView(this).apply {
                text = column.name + " (" + column.type.ifBlank { "TEXT" } + ")" + if (column.notNull) " *" else ""
                setTextColor(android.graphics.Color.WHITE)
            }
            val input = android.widget.EditText(this).apply {
                hint = if (column.notNull) (if (arabic) "مطلوب" else "Required") else (if (arabic) "اتركه فارغاً للقيمة NULL" else "Leave blank for NULL")
                setSingleLine(true)
                setTextColor(android.graphics.Color.WHITE)
            }
            layout.addView(label)
            layout.addView(input, android.widget.LinearLayout.LayoutParams(-1, -2))
            fields.add(column to input)
        }
        val scroll = android.widget.ScrollView(this).apply { addView(layout) }
        val dialog = AlertDialog.Builder(this)
            .setTitle(if (arabic) "إضافة صف إلى $table" else "Insert row into $table")
            .setView(scroll)
            .setPositiveButton(if (arabic) "حفظ الصف" else "Insert", null)
            .setNegativeButton(if (arabic) "إلغاء" else "Cancel", null)
            .create()
        dialog.setOnShowListener {
            dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener {
                try {
                    val values = android.content.ContentValues()
                    fields.forEach { (column, input) ->
                        val value = input.text.toString()
                        if (value.isEmpty()) {
                            if (column.notNull) throw IllegalArgumentException((if (arabic) "الحقل مطلوب: " else "Required field: ") + column.name)
                            values.putNull(column.name)
                        } else {
                            when (column.type.uppercase(java.util.Locale.ROOT)) {
                                "INTEGER" -> values.put(column.name, value.toLongOrNull() ?: throw IllegalArgumentException("Invalid INTEGER: " + column.name))
                                "REAL", "NUMERIC" -> values.put(column.name, value.toDoubleOrNull() ?: throw IllegalArgumentException("Invalid numeric value: " + column.name))
                                else -> values.put(column.name, value)
                            }
                        }
                    }
                    val inserted = getHusseinSqlSandboxDb().insertOrThrow(table, null, values)
                    if (inserted == -1L) throw IllegalStateException("Insert failed")
                    dialog.dismiss()
                    android.widget.Toast.makeText(this, if (arabic) "تمت إضافة الصف." else "Row inserted.", android.widget.Toast.LENGTH_SHORT).show()
                    showSandboxTable(table)
                } catch (e: Exception) {
                    android.widget.Toast.makeText(this, (if (arabic) "لم تتم الإضافة: " else "Insert failed: ") + (e.message ?: ""), android.widget.Toast.LENGTH_LONG).show()
                }
            }
        }
        dialog.show()
    }

"""
src = src.replace(marker, methods + marker, 1)
main.write_text(src, encoding="utf-8")
print("Added sandbox database explorer with table metadata, row browsing and validated row insertion")
