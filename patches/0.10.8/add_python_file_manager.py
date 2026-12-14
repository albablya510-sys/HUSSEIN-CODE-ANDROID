from pathlib import Path
ROOT = Path("hcl92/rev6work")
MAIN = ROOT / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
GRADLE = ROOT / "app/build.gradle"
source = MAIN.read_text(encoding="utf-8")
anchor = """        val outputScroll = ScrollView(this).apply {
"""
button = '''        val filesButton = Button(this).apply {
            text = t("مدير ملفات Python", "Python File Manager")
            setOnClickListener { showPythonFileManager() }
        }
        root.addView(filesButton, matchWrap())

        val saveFileButton = Button(this).apply {
            text = t("حفظ الملف", "Save file")
            setOnClickListener { saveCurrentPythonFile() }
        }
        root.addView(saveFileButton, matchWrap())

        val outputScroll = ScrollView(this).apply {
'''
if source.count(anchor) != 1:
    raise SystemExit("Could not uniquely locate output panel")
source = source.replace(anchor, button, 1)
if "private var currentPythonFile: java.io.File? = null" not in source:
    import re
    class_match = re.search(r"(?m)^class MainActivity[^\n]*\{", source)
    if class_match is None:
        raise SystemExit("Could not locate MainActivity class declaration")
    source = source[:class_match.end()] + "\n    private var currentPythonFile: java.io.File? = null\n    private var pythonFileWatcherAttached = false\n    private var isLoadingPythonFile = false" + source[class_match.end():]

marker = "    private fun looksLikeWebProject(source: String): Boolean {"
method = r'''    private fun attachPythonFileAutoSave() {
        if (pythonFileWatcherAttached) return
        sourceEditor.addTextChangedListener(object : android.text.TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {}
            override fun afterTextChanged(editable: android.text.Editable?) {
                if (isLoadingPythonFile) return
                val file = currentPythonFile ?: return
                try {
                    file.writeText(editable?.toString() ?: "", Charsets.UTF_8)
                } catch (e: Exception) {
                    outputView.text = t("تعذر الحفظ التلقائي: " + (e.message ?: "خطأ"), "Auto-save failed: " + (e.message ?: "error"))
                }
            }
        })
        pythonFileWatcherAttached = true
    }

    private fun saveCurrentPythonFile() {
        val file = currentPythonFile
        if (file == null) {
            android.widget.Toast.makeText(this, t("افتح ملفاً أو أنشئ ملفاً أولاً", "Open or create a file first"), android.widget.Toast.LENGTH_LONG).show()
            return
        }
        try {
            val editorContent = sourceEditor.text.toString()
            file.writeText(editorContent, Charsets.UTF_8)
            val diskContent = file.readText(Charsets.UTF_8)
            if (diskContent != editorContent) throw java.io.IOException("Saved content verification failed")
            outputView.text = t("تم حفظ الملف والتحقق منه: " + file.name, "File saved and verified: " + file.name)
            android.widget.Toast.makeText(this, t("تم حفظ الملف بنجاح", "File saved successfully"), android.widget.Toast.LENGTH_SHORT).show()
        } catch (e: Exception) {
            outputView.text = t("فشل حفظ الملف: " + (e.message ?: "خطأ غير معروف"), "Could not save file: " + (e.message ?: "Unknown error"))
        }
    }

    private fun pythonWorkspace(): java.io.File =
        java.io.File(filesDir, "python_workspace").apply { mkdirs() }

    private fun showPythonFileManager() {
        val files = pythonWorkspace().listFiles()
            ?.filter { it.isFile && !it.name.startsWith(".") }
            ?.sortedBy { it.name.lowercase() }?.toTypedArray() ?: emptyArray()
        val dialog = android.app.AlertDialog.Builder(this)
            .setTitle(t("ملفات Python المحفوظة", "Saved Python files"))
            .setItems(files.map { it.name }.toTypedArray()) { _, which ->
                val selected = files[which]
                try {
                    currentPythonFile = selected
                    val loadedContent = selected.readText(Charsets.UTF_8)
                    isLoadingPythonFile = true
                    sourceEditor.post {
                        try {
                            sourceEditor.setText(loadedContent)
                            val editorContent = sourceEditor.text?.toString() ?: ""
                            if (editorContent != loadedContent) {
                                outputView.text = t("تعذر استرجاع محتوى الملف بالكامل", "Could not restore the full file content")
                            } else {
                                outputView.text = t("تم فتح الملف: " + selected.name + " — " + loadedContent.length + " حرف", "Opened " + selected.name + " — " + loadedContent.length + " characters")
                            }
                        } finally {
                            isLoadingPythonFile = false
                        }
                    }
                    attachPythonFileAutoSave()
                } catch (e: Exception) {
                    android.widget.Toast.makeText(this, e.message ?: "Read error", android.widget.Toast.LENGTH_LONG).show()
                }
            }
            .setPositiveButton(t("ملف جديد", "New file")) { _, _ -> promptNewPythonFile() }
            .setNegativeButton(t("إغلاق", "Close"), null).create()
        dialog.setOnShowListener {
            dialog.listView.setOnItemLongClickListener { _, _, which, _ ->
                val selected = files[which]
                android.app.AlertDialog.Builder(this).setTitle(selected.name)
                    .setItems(arrayOf(t("إعادة تسمية", "Rename"), t("حذف", "Delete"), t("مشاركة المحتوى", "Share contents"))) { _, action ->
                        when (action) {
                            0 -> promptRenamePythonFile(selected)
                            1 -> android.app.AlertDialog.Builder(this)
                                .setMessage(t("حذف الملف " + selected.name + "؟", "Delete " + selected.name + "?"))
                                .setPositiveButton(t("حذف", "Delete")) { _, _ ->
                                    if (!selected.delete()) android.widget.Toast.makeText(this, t("تعذر حذف الملف", "Could not delete file"), android.widget.Toast.LENGTH_LONG).show()
                                }.setNegativeButton(t("إلغاء", "Cancel"), null).show()
                            2 -> try {
                                val send = android.content.Intent(android.content.Intent.ACTION_SEND).apply {
                                    type = "text/plain"
                                    putExtra(android.content.Intent.EXTRA_SUBJECT, selected.name)
                                    putExtra(android.content.Intent.EXTRA_TEXT, selected.readText(Charsets.UTF_8))
                                }
                                startActivity(android.content.Intent.createChooser(send, t("مشاركة الملف", "Share file")))
                            } catch (e: Exception) {
                                android.widget.Toast.makeText(this, e.message ?: "Share error", android.widget.Toast.LENGTH_LONG).show()
                            }
                        }
                    }.show()
                true
            }
        }
        dialog.show()
    }

    private fun promptNewPythonFile() {
        val nameInput = android.widget.EditText(this).apply { hint = "example.py"; setSingleLine(true) }
        android.app.AlertDialog.Builder(this).setTitle(t("إنشاء ملف جديد", "Create new file"))
            .setView(nameInput).setPositiveButton(t("إنشاء", "Create")) { _, _ ->
                val name = nameInput.text.toString().trim()
                if (!name.matches(Regex("[A-Za-z0-9_ .-]{1,64}")) || name == "." || name == "..") {
                    android.widget.Toast.makeText(this, t("اسم الملف غير صالح", "Invalid file name"), android.widget.Toast.LENGTH_LONG).show()
                    return@setPositiveButton
                }
                val file = java.io.File(pythonWorkspace(), name)
                if (file.exists()) android.widget.Toast.makeText(this, t("الملف موجود مسبقاً", "File already exists"), android.widget.Toast.LENGTH_LONG).show()
                else try {
                    file.createNewFile()
                    currentPythonFile = file
                    sourceEditor.setText("")
                    attachPythonFileAutoSave()
                    outputView.text = t("تم إنشاء الملف: " + name, "Created file: " + name)
                } catch (e: Exception) {
                    android.widget.Toast.makeText(this, e.message ?: "Create error", android.widget.Toast.LENGTH_LONG).show()
                }
            }.setNegativeButton(t("إلغاء", "Cancel"), null).show()
    }

    private fun promptRenamePythonFile(file: java.io.File) {
        val nameInput = android.widget.EditText(this).apply { setText(file.name); setSingleLine(true) }
        android.app.AlertDialog.Builder(this).setTitle(t("إعادة تسمية الملف", "Rename file"))
            .setView(nameInput).setPositiveButton(t("حفظ", "Save")) { _, _ ->
                val name = nameInput.text.toString().trim()
                if (!name.matches(Regex("[A-Za-z0-9_ .-]{1,64}")) || name == "." || name == "..") {
                    android.widget.Toast.makeText(this, t("اسم الملف غير صالح", "Invalid file name"), android.widget.Toast.LENGTH_LONG).show()
                    return@setPositiveButton
                }
                val target = java.io.File(pythonWorkspace(), name)
                if (target.exists() || !file.renameTo(target)) android.widget.Toast.makeText(this, t("تعذرت إعادة التسمية", "Rename failed"), android.widget.Toast.LENGTH_LONG).show()
            }.setNegativeButton(t("إلغاء", "Cancel"), null).show()
    }

'''
if source.count(marker) != 1:
    raise SystemExit("Could not locate method insertion point")
source = source.replace(marker, method + marker, 1)
MAIN.write_text(source, encoding="utf-8")
gradle = GRADLE.read_text(encoding="utf-8")
if "versionName '0.10.7'" in gradle:
    gradle = gradle.replace("versionName '0.10.7'", "versionName '0.10.9'", 1)
elif "versionName '0.10.8'" not in gradle:
    raise SystemExit("Could not safely identify app version")
GRADLE.write_text(gradle, encoding="utf-8")
print("Added Python file manager and version 0.10.8")
