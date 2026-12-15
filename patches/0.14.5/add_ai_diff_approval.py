from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")
anchor = '        page.addView(securityReview, matchWrap())'
addition = r'''
        val proposeChange = Button(this).apply {
            text = if (husseinAiEnglish) "Propose code change" else "اقترح تعديل للكود"
            isAllCaps = false
            setOnClickListener {
                input.setText(if (husseinAiEnglish)
                    """Propose a minimal change for the selected project. Return ONLY one unified diff in a fenced diff code block. Modify exactly one existing project file, use standard --- a/path and +++ b/path headers and standard @@ hunks, and include context lines. Do not claim the change has been applied. If context is insufficient, ask a question."""
                else
                    """اقترح تعديلاً محدوداً على المشروع. أرجع فرقاً موحداً واحداً فقط داخل كتلة diff. عدّل ملفاً واحداً موجوداً داخل المشروع، مع ترويسة --- a/path و+++ b/path ومقاطع @@ القياسية وأسطر سياق كافية. لا تدّعِ تطبيق التعديل. إذا كانت المعلومات غير كافية فاسألني.""")
                input.setSelection(input.text.length)
            }
        }
        page.addView(proposeChange, matchWrap())

        val previewChange = Button(this).apply {
            text = if (husseinAiEnglish) "Preview & approve last change" else "معاينة واعتماد آخر تعديل"
            isAllCaps = false
            setOnClickListener {
                val selectedName = getPreferences(MODE_PRIVATE).getString("selected_project", "") ?: ""
                val projectRoot = if (selectedName.isNotBlank()) java.io.File(projectsRoot(), selectedName).canonicalFile else null
                if (projectRoot == null || !projectRoot.isDirectory) {
                    android.widget.Toast.makeText(this@MainActivity, "اختر مشروعاً أولاً", android.widget.Toast.LENGTH_LONG).show()
                    return@setOnClickListener
                }
                val lastReply = (history.length() - 1 downTo 0).firstNotNullOfOrNull { i ->
                    history.optJSONObject(i)?.takeIf { it.optString("role") == "assistant" }?.optString("content")
                } ?: ""
                val fence = "~~~"
                val diffText = Regex("(?s)" + fence + "diff\\s*(.*?)" + fence).find(lastReply)?.groupValues?.get(1)
                    ?: Regex("(?m)^--- a/.*[\\s\\S]*").find(lastReply)?.value
                if (diffText.isNullOrBlank()) {
                    android.widget.Toast.makeText(this@MainActivity, "لم أجد فرقاً موحداً في آخر رد.", android.widget.Toast.LENGTH_LONG).show()
                    return@setOnClickListener
                }
                try {
                    val lines = diffText.trim().lines()
                    val oldHeader = lines.firstOrNull { it.startsWith("--- ") } ?: throw IllegalArgumentException("Missing --- header")
                    val newHeader = lines.firstOrNull { it.startsWith("+++ ") } ?: throw IllegalArgumentException("Missing +++ header")
                    val oldPath = oldHeader.removePrefix("--- ").removePrefix("a/").trim()
                    val newPath = newHeader.removePrefix("+++ ").removePrefix("b/").trim()
                    if (oldPath == "/dev/null" || newPath == "/dev/null" || oldPath != newPath ||
                        oldPath.startsWith("/") || oldPath.split('/').any { it == ".." || it.isBlank() }) {
                        throw IllegalArgumentException("يسمح بتعديل ملف موجود واحد داخل المشروع فقط")
                    }
                    val target = java.io.File(projectRoot, oldPath).canonicalFile
                    val rootPrefix = projectRoot.path + java.io.File.separator
                    if (!target.path.startsWith(rootPrefix) || !target.isFile) throw IllegalArgumentException("مسار الملف غير صالح أو غير موجود")
                    val original = target.readText(Charsets.UTF_8)
                    val originalLines = original.split("\\n")
                    val output = mutableListOf<String>()
                    var sourceIndex = 0
                    var changed = false
                    val hunkRegex = Regex("^@@ -(\\\\d+)(?:,(\\\\d+))? \\+(\\\\d+)(?:,(\\\\d+))? @@.*$")
                    var index = 0
                    while (index < lines.size) {
                        val line = lines[index]
                        if (!line.startsWith("@@ ")) { index++; continue }
                        if (!hunkRegex.matches(line)) throw IllegalArgumentException("Invalid hunk header")
                        val oldStart = hunkRegex.matchEntire(line)!!.groupValues[1].toInt()
                        val targetIndex = if (oldStart == 0) 0 else oldStart - 1
                        if (targetIndex < sourceIndex || targetIndex > originalLines.size) throw IllegalArgumentException("Invalid hunk position")
                        while (sourceIndex < targetIndex) output.add(originalLines[sourceIndex++])
                        index++
                        while (index < lines.size && !lines[index].startsWith("@@ ") && !lines[index].startsWith("--- ")) {
                            val hunkLine = lines[index]
                            when {
                                hunkLine.startsWith(" ") -> {
                                    val expected = hunkLine.substring(1)
                                    if (sourceIndex >= originalLines.size || originalLines[sourceIndex] != expected) throw IllegalArgumentException("Context mismatch")
                                    output.add(expected); sourceIndex++
                                }
                                hunkLine.startsWith("-") -> {
                                    val expected = hunkLine.substring(1)
                                    if (sourceIndex >= originalLines.size || originalLines[sourceIndex] != expected) throw IllegalArgumentException("Removed line mismatch")
                                    sourceIndex++; changed = true
                                }
                                hunkLine.startsWith("+") -> { output.add(hunkLine.substring(1)); changed = true }
                                hunkLine.startsWith("\\\\") -> {}
                                else -> throw IllegalArgumentException("Unsupported diff line")
                            }
                            index++
                        }
                    }
                    while (sourceIndex < originalLines.size) output.add(originalLines[sourceIndex++])
                    if (!changed) throw IllegalArgumentException("Diff contains no changes")
                    val updated = output.joinToString("\\n")
                    val preview = android.widget.TextView(this@MainActivity).apply {
                        text = "FILE: " + oldPath + "\\n\\n--- ORIGINAL ---\\n" + original.take(2500) +
                            "\\n\\n+++ PROPOSED +++\\n" + updated.take(2500)
                        textSize = 12f
                        typeface = android.graphics.Typeface.MONOSPACE
                        setTextIsSelectable(true)
                        setPadding(dp(12), dp(12), dp(12), dp(12))
                    }
                    val previewScroll = android.widget.ScrollView(this@MainActivity).apply { addView(preview) }
                    android.app.AlertDialog.Builder(this@MainActivity)
                        .setTitle("معاينة التعديل — " + oldPath)
                        .setView(previewScroll)
                        .setNegativeButton("إلغاء", null)
                        .setPositiveButton("موافقة وتطبيق") { _, _ ->
                            try {
                                if (target.readText(Charsets.UTF_8) != original) throw IllegalStateException("تغير الملف بعد المعاينة")
                                val backupDir = java.io.File(filesDir, "project_backups").apply { mkdirs() }
                                val stamp = java.text.SimpleDateFormat("yyyyMMdd_HHmmss", java.util.Locale.US).format(java.util.Date())
                                val backup = java.io.File(backupDir, "before_ai_" + stamp + "_" + target.name + ".bak")
                                backup.writeText(original, Charsets.UTF_8)
                                val temp = java.io.File(target.parentFile, target.name + ".hussein_tmp")
                                temp.writeText(updated, Charsets.UTF_8)
                                if (temp.readText(Charsets.UTF_8) != updated || !temp.renameTo(target)) {
                                    temp.delete()
                                    throw java.io.IOException("Could not safely replace target file")
                                }
                                if (target.readText(Charsets.UTF_8) != updated) {
                                    target.writeText(original, Charsets.UTF_8)
                                    throw java.io.IOException("Verification failed; original restored")
                                }
                                android.widget.Toast.makeText(this@MainActivity, "تم تطبيق التعديل بعد موافقتك، والنسخة الأصلية محفوظة.", android.widget.Toast.LENGTH_LONG).show()
                            } catch (e: Exception) {
                                android.widget.Toast.makeText(this@MainActivity, "لم يُطبّق التعديل: " + (e.message ?: "خطأ"), android.widget.Toast.LENGTH_LONG).show()
                            }
                        }.show()
                } catch (e: Exception) {
                    android.widget.Toast.makeText(this@MainActivity, "تعذرت معاينة الفرق: " + (e.message ?: "صيغة غير مدعومة"), android.widget.Toast.LENGTH_LONG).show()
                }
            }
        }
        page.addView(previewChange, matchWrap())
'''
if src.count(anchor) != 1:
    raise SystemExit("Could not find security review insertion point")
src = src.replace(anchor, anchor + "\\n" + addition, 1)
main.write_text(src, encoding="utf-8")
print("Added one-file unified-diff preview, explicit approval, backup, and guarded application")
