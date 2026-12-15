from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")

anchor = '''        content.addView(tasksButton, android.widget.LinearLayout.LayoutParams(-1, -2))'''
if src.count(anchor) != 1:
    raise SystemExit("Could not uniquely locate task tracker button")
button = r'''
        val analyzerButton = Button(this).apply {
            text = if (husseinAiEnglish) "Analyze project idea" else "تحليل فكرة المشروع"
            isAllCaps = false
            setOnClickListener { showAiAnalysisProjectChooser() }
        }
        content.addView(analyzerButton, android.widget.LinearLayout.LayoutParams(-1, -2))
'''
src = src.replace(anchor, anchor + "\n" + button.rstrip(), 1)

marker = "    private fun looksLikeWebProject(source: String): Boolean {"
if src.count(marker) != 1:
    raise SystemExit("Could not uniquely locate analyzer insertion point")

methods = r'''
    private fun showAiAnalysisProjectChooser() {
        val projects = projectsRoot().listFiles()
            ?.filter { it.isDirectory && !it.name.startsWith(".") && java.io.File(it, "IDEA.txt").isFile }
            ?.sortedBy { it.name.lowercase() } ?: emptyList()
        val arabic = !husseinAiEnglish
        if (projects.isEmpty()) {
            android.widget.Toast.makeText(this,
                if (arabic) "لا توجد أفكار محفوظة لتحليلها. أنشئ مشروعاً أولاً." else "No saved project ideas to analyze. Create a project first.",
                android.widget.Toast.LENGTH_LONG).show()
            return
        }
        AlertDialog.Builder(this)
            .setTitle(if (arabic) "اختر فكرة لتحليلها" else "Choose an idea to analyze")
            .setItems(projects.map { "✦ " + it.name }.toTypedArray()) { _, index ->
                generateProjectAnalysisReport(projects[index])
            }
            .setNegativeButton(if (arabic) "إغلاق" else "Close", null)
            .show()
    }

    private fun generateProjectAnalysisReport(project: java.io.File) {
        val arabic = !husseinAiEnglish
        try {
            val ideaFile = java.io.File(project, "IDEA.txt")
            val idea = ideaFile.readText(Charsets.UTF_8).trim()
            val requirementsFile = java.io.File(project, "docs/REQUIREMENTS.md")
            val requirements = if (requirementsFile.isFile) requirementsFile.readText(Charsets.UTF_8) else ""
            val sourceText = (idea + "\n" + requirements).lowercase(java.util.Locale.ROOT)

            val modules = mutableListOf<String>()
            fun detect(keys: List<String>, ar: String, en: String) {
                if (keys.any { sourceText.contains(it.lowercase(java.util.Locale.ROOT)) }) {
                    modules.add(if (arabic) ar else en)
                }
            }
            detect(listOf("حساب", "مستخدم", "تسجيل", "login", "account", "user", "authentication"), "إدارة الحسابات وتسجيل الدخول", "Accounts and authentication")
            detect(listOf("دفع", "فاتورة", "مالي", "payment", "invoice", "billing", "finance"), "المدفوعات والفواتير", "Payments and billing")
            detect(listOf("طلب", "توصيل", "شحن", "order", "delivery", "shipment"), "إدارة الطلبات والتوصيل", "Orders and delivery")
            detect(listOf("مخزون", "منتج", "مستودع", "inventory", "product", "warehouse"), "المنتجات والمخزون", "Products and inventory")
            detect(listOf("رسالة", "إشعار", "محادثة", "notification", "message", "chat"), "الإشعارات والمراسلات", "Notifications and messaging")
            detect(listOf("تقرير", "إحصاء", "تحليل", "report", "analytics", "statistics"), "التقارير والتحليلات", "Reports and analytics")
            detect(listOf("خريطة", "موقع", "مكاني", "map", "location", "gps"), "المواقع والخرائط", "Maps and location")
            detect(listOf("صورة", "ملف", "مستند", "كاميرا", "image", "file", "document", "camera"), "الملفات والوسائط", "Files and media")
            if (modules.isEmpty()) modules.add(if (arabic) "تحديد الوحدات بعد تفصيل الوظائف مع صاحب المشروع" else "Define modules after reviewing detailed requirements")

            val functional = if (arabic) listOf(
                "تحديد كل وظيفة ومدخلاتها ومخرجاتها.",
                "رسم مسار الاستخدام الأساسي لكل فئة مستخدم.",
                "تحديد حالات النجاح والفشل والبيانات الفارغة.",
                "تحديد قواعد العمل والتحقق من المدخلات."
            ) else listOf(
                "Define each feature, its inputs and outputs.",
                "Map the primary user journey for each role.",
                "Define success, failure and empty-data states.",
                "Specify business rules and input validation."
            )
            val nonFunctional = if (arabic) listOf(
                "الأمان والخصوصية والتحكم بالصلاحيات.",
                "الأداء والاستقرار وقابلية التوسع.",
                "سهولة الاستخدام وإمكانية الوصول.",
                "النسخ الاحتياطي والاستعادة ومراقبة الأخطاء."
            ) else listOf(
                "Security, privacy and access control.",
                "Performance, reliability and scalability.",
                "Usability and accessibility.",
                "Backup, recovery and error monitoring."
            )
            val candidateEntities = mutableListOf<String>()
            if (modules.any { it.contains("الحسابات") || it.contains("Accounts") }) candidateEntities.add(if (arabic) "المستخدمون / Users" else "Users")
            if (modules.any { it.contains("الطلبات") || it.contains("Orders") }) candidateEntities.add(if (arabic) "الطلبات / Orders" else "Orders")
            if (modules.any { it.contains("المنتجات") || it.contains("Products") }) candidateEntities.add(if (arabic) "المنتجات / Products" else "Products")
            if (modules.any { it.contains("المدفوعات") || it.contains("Payments") }) candidateEntities.add(if (arabic) "المدفوعات / Payments" else "Payments")
            if (candidateEntities.isEmpty()) candidateEntities.add(if (arabic) "تُحدد الكيانات بعد اعتماد المتطلبات" else "Entities to be defined after requirements approval")

            val report = buildString {
                append(if (arabic) "# تقرير تحليل الفكرة\n\n" else "# Project Idea Analysis\n\n")
                append((if (arabic) "## المشروع\n" else "## Project\n") + project.name + "\n\n")
                append((if (arabic) "## الفكرة الأصلية\n" else "## Original idea\n") + idea + "\n\n")
                append(if (arabic) "## الوحدات المحتملة (استنتاج أولي من الكلمات المدخلة)\n" else "## Candidate modules (initial keyword-based inference)\n")
                modules.forEach { append("- " + it + "\n") }
                append("\n" + (if (arabic) "## المتطلبات الوظيفية المقترحة للمراجعة\n" else "## Functional requirements to review\n"))
                functional.forEach { append("- " + it + "\n") }
                append("\n" + (if (arabic) "## المتطلبات غير الوظيفية المقترحة\n" else "## Suggested non-functional requirements\n"))
                nonFunctional.forEach { append("- " + it + "\n") }
                append("\n" + (if (arabic) "## كيانات بيانات مرشحة وليست مخطط قاعدة بيانات معتمداً\n" else "## Candidate data entities, not an approved database schema\n"))
                candidateEntities.forEach { append("- " + it + "\n") }
                append("\n" + (if (arabic) "## أسئلة يجب حسمها\n" else "## Questions to resolve\n"))
                val questions = if (arabic) listOf(
                    "من هم المستخدمون وما صلاحيات كل فئة؟",
                    "ما البيانات التي يجب حفظها ومدة الاحتفاظ بها؟",
                    "هل يحتاج النظام إلى اتصال بخدمات خارجية؟",
                    "ما أهم سيناريوهات الاستخدام ومعايير قبولها؟",
                    "ما متطلبات الخصوصية والنسخ الاحتياطي؟"
                ) else listOf(
                    "Who are the users and what can each role access?",
                    "What data is stored and for how long?",
                    "Which external services are required?",
                    "What are the key user journeys and acceptance criteria?",
                    "What are the privacy and backup requirements?"
                )
                questions.forEach { append("- " + it + "\n") }
                append("\n" + (if (arabic) "## حدود هذا التقرير\nهذا تحليل أولي محلي قائم على مطابقة كلمات مفتاحية وقواعد ثابتة، وليس استدلالاً من نموذج ذكاء اصطناعي متصل. كل الوحدات والكيانات المقترحة تحتاج مراجعة واعتماداً قبل التصميم أو البرمجة.\n" else "## Report limitations\nThis is a local preliminary analysis based on keyword matching and fixed rules, not reasoning from a connected AI model. All suggested modules and entities require review and approval before design or implementation.\n"))
            }
            val reportFile = java.io.File(project, "docs/IDEA_ANALYSIS.md")
            reportFile.parentFile?.mkdirs()
            reportFile.writeText(report, Charsets.UTF_8)
            val view = android.widget.TextView(this).apply {
                text = report
                textSize = 14f
                setTextColor(android.graphics.Color.WHITE)
                setPadding(18, 14, 18, 14)
            }
            val scroll = android.widget.ScrollView(this).apply { addView(view) }
            AlertDialog.Builder(this)
                .setTitle(if (arabic) "نتيجة تحليل الفكرة" else "Idea analysis result")
                .setView(scroll)
                .setPositiveButton(if (arabic) "فتح ملفات المشروع" else "Open project files") { _, _ ->
                    showProjectFiles(project)
                }
                .setNegativeButton(if (arabic) "إغلاق" else "Close", null)
                .show()
            android.widget.Toast.makeText(this,
                if (arabic) "تم حفظ التقرير داخل docs/IDEA_ANALYSIS.md" else "Report saved to docs/IDEA_ANALYSIS.md",
                android.widget.Toast.LENGTH_LONG).show()
        } catch (e: Exception) {
            android.widget.Toast.makeText(this,
                (if (arabic) "تعذر تحليل الفكرة: " else "Could not analyze idea: ") + (e.message ?: ""),
                android.widget.Toast.LENGTH_LONG).show()
        }
    }

'''
src = src.replace(marker, methods + marker, 1)
main.write_text(src, encoding="utf-8")
print("Added local preliminary idea analysis report")
