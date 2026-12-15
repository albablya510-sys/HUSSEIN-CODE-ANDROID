from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")

anchor = '''        content.addView(schemaManagerButton, android.widget.LinearLayout.LayoutParams(-1, -2))'''
if src.count(anchor) != 1:
    raise SystemExit("Could not uniquely locate schema manager button")

button = r'''
        val sqlSandboxButton = Button(this).apply {
            text = if (husseinAiEnglish) "SQL query lab (sandbox)" else "مختبر استعلامات SQL (تجريبي)"
            isAllCaps = false
            setOnClickListener { showSqlSandboxEditor() }
        }
        content.addView(sqlSandboxButton, android.widget.LinearLayout.LayoutParams(-1, -2))
'''
src = src.replace(anchor, anchor + "\n" + button.rstrip(), 1)

marker = "    private fun looksLikeWebProject(source: String): Boolean {"
if src.count(marker) != 1:
    raise SystemExit("Could not uniquely locate SQL sandbox insertion point")

methods = r'''
    private var husseinSqlSandboxDb: android.database.sqlite.SQLiteDatabase? = null

    private fun getHusseinSqlSandboxDb(): android.database.sqlite.SQLiteDatabase {
        val existing = husseinSqlSandboxDb
        if (existing != null && existing.isOpen) return existing
        return android.database.sqlite.SQLiteDatabase.create(null).also { husseinSqlSandboxDb = it }
    }

    private fun showSqlSandboxEditor() {
        val arabic = !husseinAiEnglish
        val editor = android.widget.EditText(this).apply {
            hint = if (arabic) "اكتب استعلام SQL هنا...\nمثال:\nCREATE TABLE demo (id INTEGER PRIMARY KEY, name TEXT);\nINSERT INTO demo (name) VALUES ('Ali');\nSELECT * FROM demo;" else "Write SQL here...\nExample:\nCREATE TABLE demo (id INTEGER PRIMARY KEY, name TEXT);\nINSERT INTO demo (name) VALUES ('Ali');\nSELECT * FROM demo;"
            setTextColor(android.graphics.Color.WHITE)
            setHintTextColor(android.graphics.Color.LTGRAY)
            textSize = 13f
            typeface = android.graphics.Typeface.MONOSPACE
            gravity = android.view.Gravity.TOP or android.view.Gravity.START
            minLines = 9
            setHorizontallyScrolling(false)
            inputType = android.text.InputType.TYPE_CLASS_TEXT or
                android.text.InputType.TYPE_TEXT_FLAG_MULTI_LINE or
                android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS
            setPadding(18, 14, 18, 14)
        }
        val scroll = android.widget.ScrollView(this).apply { addView(editor) }
        val dialog = AlertDialog.Builder(this)
            .setTitle(if (arabic) "مختبر SQL المعزول" else "Isolated SQL Sandbox")
            .setMessage(if (arabic)
                "قاعدة بيانات مؤقتة داخل ذاكرة التطبيق فقط. لا تتصل بقاعدة الإنتاج ولا تحفظ البيانات بعد إغلاق المختبر. SELECT للقراءة، وأوامر CREATE/INSERT/UPDATE/DELETE/ALTER/DROP للتجربة المحلية فقط."
                else
                "Temporary in-memory database only. No production connection; data is discarded when the lab closes. SELECT is read-only; CREATE/INSERT/UPDATE/DELETE/ALTER/DROP run only in this local sandbox.")
            .setView(scroll)
            .setPositiveButton(if (arabic) "فحص وتنفيذ" else "Validate & run", null)
            .setNeutralButton(if (arabic) "مسح قاعدة التجربة" else "Reset sandbox", null)
            .setNegativeButton(if (arabic) "إغلاق" else "Close", null)
            .create()
        dialog.setOnShowListener {
            dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener {
                val sql = editor.text.toString()
                try {
                    val result = executeHusseinSandboxSql(sql)
                    showSqlSandboxResult(result)
                } catch (e: Exception) {
                    android.widget.Toast.makeText(this,
                        (if (arabic) "رفض الاستعلام أو فشل: " else "Query rejected or failed: ") + (e.message ?: ""),
                        android.widget.Toast.LENGTH_LONG).show()
                }
            }
            dialog.getButton(AlertDialog.BUTTON_NEUTRAL).setOnClickListener {
                AlertDialog.Builder(this)
                    .setTitle(if (arabic) "إعادة ضبط قاعدة التجربة؟" else "Reset sandbox database?")
                    .setMessage(if (arabic) "سيتم حذف كل الجداول والبيانات المؤقتة داخل المختبر فقط." else "Only temporary tables and data in this sandbox will be deleted.")
                    .setPositiveButton(if (arabic) "إعادة الضبط" else "Reset") { _, _ ->
                        try {
                            husseinSqlSandboxDb?.close()
                            husseinSqlSandboxDb = android.database.sqlite.SQLiteDatabase.create(null)
                            android.widget.Toast.makeText(this,
                                if (arabic) "تمت إعادة ضبط قاعدة التجربة." else "Sandbox reset.",
                                android.widget.Toast.LENGTH_SHORT).show()
                        } catch (e: Exception) {
                            android.widget.Toast.makeText(this, e.message ?: "Reset failed", android.widget.Toast.LENGTH_LONG).show()
                        }
                    }
                    .setNegativeButton(if (arabic) "إلغاء" else "Cancel", null)
                    .show()
            }
        }
        dialog.show()
    }

    private fun executeHusseinSandboxSql(rawSql: String): String {
        val arabic = !husseinAiEnglish
        val sql = rawSql.trim()
        if (sql.isEmpty()) throw IllegalArgumentException(if (arabic) "اكتب استعلاماً أولاً." else "Enter a SQL statement first.")
        if (sql.contains('\u0000')) throw IllegalArgumentException("NUL characters are not allowed")
        val normalized = sql.removeSuffix(";").trim()
        if (normalized.isEmpty() || normalized.contains(';'))
            throw IllegalArgumentException(if (arabic) "نفّذ تعليمة واحدة فقط في كل مرة." else "Run exactly one statement at a time.")
        if (Regex("""(?is)(--|/\*|\*/|#)""").containsMatchIn(normalized))
            throw IllegalArgumentException(if (arabic) "التعليقات غير مسموحة في المختبر؛ أزلها ثم أعد المحاولة." else "SQL comments are not allowed in the sandbox.")
        val first = Regex("""(?i)^([A-Z]+)\b""").find(normalized)?.groupValues?.get(1)?.uppercase(java.util.Locale.ROOT)
            ?: throw IllegalArgumentException("Could not identify SQL statement")
        val db = getHusseinSqlSandboxDb()
        if (first == "SELECT" || first == "EXPLAIN") {
            val cursor = db.rawQuery(normalized, null)
            cursor.use {
                val output = StringBuilder()
                val names = it.columnNames
                output.append(names.joinToString(" | ")).append('\n')
                output.append("-".repeat(names.sumOf { name -> name.length.coerceAtLeast(3) + 3 })).append('\n')
                var count = 0
                while (it.moveToNext() && count < 100) {
                    val values = names.indices.map { index ->
                        if (it.isNull(index)) "NULL" else it.getString(index)?.replace("\n", " ") ?: ""
                    }
                    output.append(values.joinToString(" | ")).append('\n')
                    count++
                }
                output.append("\n").append(if (arabic) "عدد الصفوف المعروضة: " else "Rows displayed: ").append(count)
                if (count == 100) output.append(if (arabic) " (الحد الأقصى 100)" else " (100-row limit)")
                return output.toString()
            }
        }
        val allowed = setOf("CREATE", "INSERT", "UPDATE", "DELETE", "REPLACE", "ALTER", "DROP")
        if (first !in allowed)
            throw IllegalArgumentException(if (arabic) "هذا النوع من الأوامر غير مسموح. المسموح SELECT وCREATE وINSERT وUPDATE وDELETE وALTER وDROP فقط." else "Statement not allowed. Only SELECT, CREATE, INSERT, UPDATE, DELETE, ALTER and DROP are permitted.")
        if (Regex("""(?i)\b(VACUUM|ATTACH|DETACH|PRAGMA|TRIGGER|VIRTUAL\s+TABLE)\b""").containsMatchIn(normalized))
            throw IllegalArgumentException(if (arabic) "الأمر يتجاوز صلاحيات المختبر المعزول." else "This command exceeds sandbox permissions.")
        db.beginTransaction()
        try {
            db.execSQL(normalized)
            db.setTransactionSuccessful()
        } finally {
            db.endTransaction()
        }
        return if (arabic) "تم تنفيذ الأمر بنجاح داخل قاعدة التجربة المؤقتة فقط." else "Statement executed successfully in the temporary sandbox only."
    }

    private fun showSqlSandboxResult(result: String) {
        val arabic = !husseinAiEnglish
        val view = android.widget.TextView(this).apply {
            text = result
            textSize = 13f
            typeface = android.graphics.Typeface.MONOSPACE
            setTextColor(android.graphics.Color.WHITE)
            setPadding(18, 14, 18, 14)
        }
        val scroll = android.widget.ScrollView(this).apply { addView(view) }
        AlertDialog.Builder(this)
            .setTitle(if (arabic) "نتيجة استعلام SQL" else "SQL query result")
            .setView(scroll)
            .setPositiveButton(if (arabic) "موافق" else "OK", null)
            .show()
    }

'''
src = src.replace(marker, methods + marker, 1)
main.write_text(src, encoding="utf-8")
print("Added isolated in-memory SQL query lab with statement validation and result preview")
