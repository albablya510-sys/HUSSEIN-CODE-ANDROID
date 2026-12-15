from pathlib import Path

path = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = path.read_text(encoding="utf-8")

old = """                projectFiles(selectedDir).take(12).forEach { file ->
                    if (projectFilesContext.length < 6000) {
                        val relative = selectedDir.toPath().relativize(file.toPath()).toString()
                        val remaining = (6000 - projectFilesContext.length).coerceAtLeast(0)
                        val content = try { file.readText(Charsets.UTF_8).take(remaining.coerceAtMost(1800)) } catch (_: Exception) { "" }
                        projectFilesContext.append("\\n--- ").append(relative).append(" ---\\n").append(content)
                    }
                }"""
new = """                val allowedExtensions = setOf("kt", "kts", "java", "py", "js", "ts", "tsx", "jsx", "html", "css", "scss", "json", "xml", "md", "txt", "sql", "yaml", "yml", "gradle", "properties", "toml", "sh", "c", "cpp", "h", "hpp", "go", "rs", "swift")
                val blockedNames = setOf(".env", ".env.local", ".env.production", "secrets.json", "credentials.json", "google-services.json", "local.properties", "id_rsa", "id_ed25519")
                projectFiles(selectedDir).asSequence()
                    .filter { file ->
                        val name = file.name.lowercase()
                        val ext = file.extension.lowercase()
                        !name.startsWith(".") && name !in blockedNames &&
                            !name.contains("secret") && !name.contains("credential") &&
                            !name.contains("token") && !name.contains("private_key") &&
                            ext in allowedExtensions && file.length() in 1..32768
                    }
                    .take(12)
                    .forEach { file ->
                        if (projectFilesContext.length < 6000) {
                            val relative = selectedDir.toPath().relativize(file.toPath()).toString()
                            val remaining = (6000 - projectFilesContext.length).coerceAtLeast(0)
                            val content = try { file.readText(Charsets.UTF_8).take(remaining.coerceAtMost(1800)) } catch (_: Exception) { "" }
                            projectFilesContext.append("\\n--- ").append(relative).append(" ---\\n").append(content)
                        }
                    }"""
if src.count(old) != 1:
    raise SystemExit("Project context file-selection anchor not found exactly once")
src = src.replace(old, new, 1)
path.write_text(src, encoding="utf-8")
print("Restrict AI project context to small text source files and exclude credentials/secrets")
