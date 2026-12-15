from pathlib import Path
import re

path = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = path.read_text(encoding="utf-8")

start = src.find("            if (selectedDir != null && selectedDir.isDirectory) {")
end = src.find("            val requestBody = JSONObject()", start)
if start < 0 or end < 0 or end <= start:
    raise SystemExit("Could not locate AI project-context block boundaries")

replacement = r'''            if (selectedDir != null && selectedDir.isDirectory) {
                val allowedExtensions = setOf("kt", "kts", "java", "py", "js", "ts", "tsx", "jsx", "html", "css", "scss", "json", "xml", "md", "txt", "sql", "yaml", "yml", "gradle", "properties", "toml", "sh", "c", "cpp", "h", "hpp", "go", "rs", "swift")
                val blockedNames = setOf(".env", ".env.local", ".env.production", "secrets.json", "credentials.json", "google-services.json", "local.properties", "id_rsa", "id_ed25519")
                projectFiles(selectedDir).asSequence()
                    .filter { file ->
                        val name = file.name.lowercase()
                        val ext = file.extension.lowercase()
                        val relative = selectedDir.toPath().relativize(file.toPath())
                        !relative.any { it.toString().startsWith(".") } &&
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
                            projectFilesContext.append("\n--- ").append(relative).append(" ---\n").append(content)
                        }
                    }
            }
'''
src = src[:start] + replacement + src[end:]
path.write_text(src, encoding="utf-8")
print("Hardened AI project context: source/text allowlist, size limits, secret and hidden path exclusions")
