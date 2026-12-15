from pathlib import Path

root = Path("hcl92/rev6work")
main = root / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
src = main.read_text(encoding="utf-8")

marker = '    private var husseinAiEnglish = false'
if "private fun showProjectToolsDialog()" in src:
    raise SystemExit("Project tools patch already applied")
if marker not in src:
    raise SystemExit("MainActivity insertion marker not found")

block = r'''
    private fun showProjectToolsDialog() {
        val projects = projectsRoot().listFiles()?.filter { it.isDirectory && !it.name.startsWith(".") }?.sortedBy { it.name.lowercase() } ?: emptyList()
        val actions = arrayOf(t("بحث في المشاريع", "Search projects"), t("نسخ مشروع", "Clone project"), t("معلومات المشروع", "Project information"), t("إنشاء نسخة احتياطية", "Create backup"), t("استعادة نسخة احتياطية", "Restore backup"))
        AlertDialog.Builder(this).setTitle(t("أدوات المشاريع", "Project tools")).setItems(actions) { _, action ->
            if (action == 0) promptProjectSearch()
            else if (action == 4) showProjectBackupRestore()
            else if (projects.isEmpty()) android.widget.Toast.makeText(this, t("لا توجد مشاريع", "No projects found"), android.widget.Toast.LENGTH_SHORT).show()
            else AlertDialog.Builder(this).setTitle(t("اختر المشروع", "Choose a project"))
                .setItems(projects.map { "📁 " + it.name }.toTypedArray()) { _, index ->
                    val project = projects[index]
                    when (action) {
                        1 -> cloneProject(project)
                        2 -> showProjectInformation(project)
                        3 -> createProjectBackup(project)
                    }
                }.show()
        }.setNegativeButton(t("إغلاق", "Close"), null).show()
    }

    private fun cloneProject(source: java.io.File) {
        val baseName = source.name + "_نسخة"
        var name = baseName
        var counter = 2
        while (java.io.File(projectsRoot(), name).exists()) { name = baseName + counter; counter++ }
        val target = java.io.File(projectsRoot(), name)
        try {
            source.copyRecursively(target, overwrite = false)
            getPreferences(MODE_PRIVATE).edit().putString("selected_project", name).apply()
            android.widget.Toast.makeText(this, t("تم نسخ المشروع: " + name, "Project cloned: " + name), android.widget.Toast.LENGTH_LONG).show()
            showProjectFiles(target)
        } catch (e: Exception) {
            target.deleteRecursively()
            android.widget.Toast.makeText(this, t("فشل نسخ المشروع: " + (e.message ?: ""), "Clone failed: " + (e.message ?: "")), android.widget.Toast.LENGTH_LONG).show()
        }
    }

    private fun projectFiles(dir: java.io.File): List<java.io.File> =
        dir.walkTopDown().filter { it.isFile && !it.name.startsWith(".") }.toList()

    private fun showProjectInformation(project: java.io.File) {
        val files = projectFiles(project)
        val bytes = files.sumOf { it.length() }
        val kb = bytes / 1024.0
        val date = java.text.SimpleDateFormat("yyyy-MM-dd HH:mm", java.util.Locale.getDefault()).format(java.util.Date(project.lastModified()))
        val message = t("اسم المشروع: " + project.name + "\nعدد الملفات: " + files.size + "\nالحجم: " + String.format(java.util.Locale.US, "%.1f KB", kb) + "\nآخر تعديل: " + date,
            "Project: " + project.name + "\nFiles: " + files.size + "\nSize: " + String.format(java.util.Locale.US, "%.1f KB", kb) + "\nLast modified: " + date)
        AlertDialog.Builder(this).setTitle(t("معلومات المشروع", "Project information")).setMessage(message)
            .setPositiveButton(t("حسناً", "OK"), null).show()
    }

    private fun projectBackupsRoot(): java.io.File = java.io.File(filesDir, "project_backups").apply { mkdirs() }

    private fun createProjectBackup(project: java.io.File) {
        try {
            val stamp = java.text.SimpleDateFormat("yyyyMMdd_HHmmss", java.util.Locale.US).format(java.util.Date())
            val safeName = project.name.replace(Regex("[^A-Za-z0-9_\\u0600-\\u06FF-]"), "_")
            val archive = java.io.File(projectBackupsRoot(), safeName + "_" + stamp + ".zip")
            java.util.zip.ZipOutputStream(java.io.BufferedOutputStream(java.io.FileOutputStream(archive))).use { zip ->
                projectFiles(project).forEach { file ->
                    val relative = project.toPath().relativize(file.toPath()).toString().replace(java.io.File.separatorChar, '/')
                    zip.putNextEntry(java.util.zip.ZipEntry(relative))
                    file.inputStream().use { input -> input.copyTo(zip) }
                    zip.closeEntry()
                }
            }
            android.widget.Toast.makeText(this, t("تم إنشاء النسخة الاحتياطية: " + archive.name, "Backup created: " + archive.name), android.widget.Toast.LENGTH_LONG).show()
        } catch (e: Exception) {
            android.widget.Toast.makeText(this, t("فشل إنشاء النسخة: " + (e.message ?: ""), "Backup failed: " + (e.message ?: "")), android.widget.Toast.LENGTH_LONG).show()
        }
    }

    private fun showProjectBackupRestore() {
        val backups = projectBackupsRoot().listFiles()?.filter { it.isFile && it.extension.equals("zip", true) }?.sortedByDescending { it.lastModified() } ?: emptyList()
        if (backups.isEmpty()) {
            AlertDialog.Builder(this).setMessage(t("لا توجد نسخ احتياطية بعد. أنشئ نسخة من أدوات المشروع أولاً.", "No backups found. Create a backup from Project Tools first."))
                .setPositiveButton(t("حسناً", "OK"), null).show()
            return
        }
        AlertDialog.Builder(this).setTitle(t("اختر نسخة للاستعادة", "Choose a backup to restore"))
            .setItems(backups.map { it.name }.toTypedArray()) { _, index -> restoreProjectBackup(backups[index]) }
            .setNegativeButton(t("إلغاء", "Cancel"), null).show()
    }

    private fun restoreProjectBackup(archive: java.io.File) {
        val base = archive.nameWithoutExtension.replace(Regex("_\\d{8}_\\d{6}$"), "") + "_مستعاد"
        var name = base
        var counter = 2
        while (java.io.File(projectsRoot(), name).exists()) { name = base + counter; counter++ }
        val target = java.io.File(projectsRoot(), name)
        try {
            target.mkdirs()
            java.util.zip.ZipInputStream(java.io.BufferedInputStream(java.io.FileInputStream(archive))).use { zip ->
                var entry = zip.nextEntry
                while (entry != null) {
                    val output = java.io.File(target, entry.name).canonicalFile
                    val rootPath = target.canonicalPath + java.io.File.separator
                    if (!output.path.startsWith(rootPath)) throw java.io.IOException("Unsafe archive path")
                    if (entry.isDirectory) output.mkdirs() else {
                        output.parentFile?.mkdirs()
                        java.io.BufferedOutputStream(java.io.FileOutputStream(output)).use { out -> zip.copyTo(out) }
                    }
                    zip.closeEntry()
                    entry = zip.nextEntry
                }
            }
            getPreferences(MODE_PRIVATE).edit().putString("selected_project", name).apply()
            android.widget.Toast.makeText(this, t("تمت الاستعادة كمشروع جديد: " + name, "Restored as a new project: " + name), android.widget.Toast.LENGTH_LONG).show()
            showProjectFiles(target)
        } catch (e: Exception) {
            target.deleteRecursively()
            android.widget.Toast.makeText(this, t("فشلت الاستعادة: " + (e.message ?: ""), "Restore failed: " + (e.message ?: "")), android.widget.Toast.LENGTH_LONG).show()
        }
    }

    private fun promptProjectSearch() {
        val input = EditText(this).apply { hint = t("اسم الملف أو كلمة داخل الكود", "File name or text in code"); setSingleLine(true) }
        AlertDialog.Builder(this).setTitle(t("البحث في جميع المشاريع", "Search all projects")).setView(input)
            .setPositiveButton(t("بحث", "Search")) { _, _ ->
                val query = input.text.toString().trim()
                if (query.isBlank()) return@setPositiveButton
                val matches = mutableListOf<java.io.File>()
                projectsRoot().listFiles()?.filter { it.isDirectory }?.forEach { project ->
                    projectFiles(project).forEach { file ->
                        val nameMatch = file.name.contains(query, ignoreCase = true)
                        val contentMatch = if (!nameMatch && file.length() <= 512 * 1024 && file.extension.lowercase() in listOf("py", "kt", "java", "js", "html", "css", "txt", "json", "xml")) {
                            try { file.readText(Charsets.UTF_8).contains(query, ignoreCase = true) } catch (_: Exception) { false }
                        } else false
                        if (nameMatch || contentMatch) matches.add(file)
                    }
                }
                if (matches.isEmpty()) {
                    android.widget.Toast.makeText(this, t("لم يتم العثور على نتائج", "No results found"), android.widget.Toast.LENGTH_SHORT).show()
                } else {
                    val shown = matches.take(60)
                    AlertDialog.Builder(this).setTitle(t("نتائج البحث: " + matches.size, "Search results: " + matches.size))
                        .setItems(shown.map { it.parentFile?.parentFile?.name + "/" + it.name }.toTypedArray()) { _, index ->
                            val file = shown[index]
                            val project = projectsRoot().listFiles()?.firstOrNull { p -> file.canonicalPath.startsWith(p.canonicalPath + java.io.File.separator) }
                            if (project != null) {
                                getPreferences(MODE_PRIVATE).edit().putString("selected_project", project.name).apply()
                                openProjectFile(file)
                            }
                        }.setPositiveButton(t("إغلاق", "Close"), null).show()
                }
            }.setNegativeButton(t("إلغاء", "Cancel"), null).show()
    }

'''
src = src.replace(marker, block + marker, 1)
button_marker = '        root.addView(filesButton, matchWrap())'
if button_marker not in src:
    raise SystemExit("Project button insertion point not found")
button = '''
        val projectToolsButton = Button(this).apply {
            text = t("أدوات المشاريع: نسخ، بحث، معلومات، نسخ احتياطي", "Project tools: Clone, Search, Info, Backup")
            setOnClickListener { showProjectToolsDialog() }
        }
        root.addView(projectToolsButton, matchWrap())
'''
src = src.replace(button_marker, button_marker + "\n" + button, 1)
main.write_text(src, encoding="utf-8")

gradle = root / "app/build.gradle"
g = gradle.read_text(encoding="utf-8")
g = g.replace("versionCode 8", "versionCode 9").replace("versionName '0.11.0'", "versionName '0.11.1'")
gradle.write_text(g, encoding="utf-8")
print("Applied project tools patch 0.11.1")
