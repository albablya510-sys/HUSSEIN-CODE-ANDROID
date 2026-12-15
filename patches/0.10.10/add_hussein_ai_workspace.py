from pathlib import Path

ROOT = Path("hcl92/rev6work")
MAIN = ROOT / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
source = MAIN.read_text(encoding="utf-8")

# Add exactly one entry point to the existing home screen.
anchor = """        val outputScroll = ScrollView(this).apply {
"""
button = '''        val husseinAiButton = Button(this).apply {
            text = "✦  HUSSEIN AI"
            textSize = 18f
            isAllCaps = false
            setTextColor(android.graphics.Color.WHITE)
            background = android.graphics.drawable.GradientDrawable().apply {
                setColor(android.graphics.Color.rgb(28, 48, 78))
                cornerRadius = 24f
            }
            setPadding(18, 18, 18, 18)
            setOnClickListener { showHusseinAiWorkspace() }
        }
        root.addView(husseinAiButton, matchWrap())

        val outputScroll = ScrollView(this).apply {
'''
if source.count(anchor) != 1:
    raise SystemExit("Could not uniquely locate the home screen output panel")
if "private fun showHusseinAiWorkspace()" in source:
    raise SystemExit("HUSSEIN AI workspace already exists; refusing duplicate insertion")
source = source.replace(anchor, button, 1)

marker = "    private fun looksLikeWebProject(source: String): Boolean {"
methods = r'''    private var husseinAiEnglish = false

    private fun showHusseinAiWorkspace() {
        val dialog = android.app.Dialog(this)
        val page = android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.VERTICAL
            setPadding(20, 18, 20, 24)
            setBackgroundColor(android.graphics.Color.rgb(10, 17, 30))
        }
        val scroll = android.widget.ScrollView(this)
        val content = android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.VERTICAL
        }
        val white = android.graphics.Color.WHITE
        val muted = android.graphics.Color.rgb(183, 197, 218)

        fun label(text: String, size: Float, color: Int = white, bold: Boolean = false): android.widget.TextView =
            android.widget.TextView(this).apply {
                this.text = text
                textSize = size
                setTextColor(color)
                if (bold) setTypeface(typeface, android.graphics.Typeface.BOLD)
                setPadding(4, 8, 4, 8)
            }

        fun section(title: String, description: String, status: String = if (husseinAiEnglish) "Planned integration" else "ضمن خطة الربط") {
            val card = android.widget.LinearLayout(this).apply {
                orientation = android.widget.LinearLayout.VERTICAL
                setPadding(16, 12, 16, 12)
                background = android.graphics.drawable.GradientDrawable().apply {
                    setColor(android.graphics.Color.rgb(22, 34, 53))
                    cornerRadius = 20f
                    setStroke(1, android.graphics.Color.rgb(48, 67, 94))
                }
            }
            card.addView(label(title, 17f, white, true))
            card.addView(label(description, 13f, muted))
            card.addView(label(status, 11f, android.graphics.Color.rgb(115, 190, 255)))
            val params = android.widget.LinearLayout.LayoutParams(
                android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                android.view.ViewGroup.LayoutParams.WRAP_CONTENT
            )
            params.setMargins(0, 6, 0, 6)
            content.addView(card, params)
        }

        val top = android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.HORIZONTAL
            gravity = android.view.Gravity.CENTER_VERTICAL
        }
        val heading = android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.VERTICAL
        }
        heading.addView(label("HUSSEIN AI", 25f, white, true))
        heading.addView(label(
            if (husseinAiEnglish) "AI project engineer & creative studio" else "مهندس المشاريع والاستوديو الإبداعي الذكي",
            12f, muted
        ))
        top.addView(heading, android.widget.LinearLayout.LayoutParams(0, -2, 1f))
        val languageButton = Button(this).apply {
            text = if (husseinAiEnglish) "العربية" else "English"
            isAllCaps = false
            setOnClickListener {
                husseinAiEnglish = !husseinAiEnglish
                dialog.dismiss()
                showHusseinAiWorkspace()
            }
        }
        top.addView(languageButton)
        content.addView(top)

        val close = Button(this).apply {
            text = if (husseinAiEnglish) "Close" else "إغلاق"
            isAllCaps = false
            setOnClickListener { dialog.dismiss() }
        }
        val ideaLabel = label(
            if (husseinAiEnglish) "Describe the project you want to create" else "اكتب فكرة المشروع الذي تريد إنشاءه",
            16f, white, true
        )
        content.addView(ideaLabel)
        val ideaInput = android.widget.EditText(this).apply {
            hint = if (husseinAiEnglish) "Example: Build a secure data management app..." else "مثال: أريد إنشاء تطبيق لإدارة البيانات وحمايتها..."
            minLines = 3
            gravity = android.view.Gravity.TOP or android.view.Gravity.START
            setTextColor(white)
            setHintTextColor(muted)
            setPadding(14, 12, 14, 12)
            background = android.graphics.drawable.GradientDrawable().apply {
                setColor(android.graphics.Color.rgb(22, 34, 53))
                cornerRadius = 16f
                setStroke(1, android.graphics.Color.rgb(48, 67, 94))
            }
        }
        content.addView(ideaInput, android.widget.LinearLayout.LayoutParams(-1, -2))
        content.addView(label(
            if (husseinAiEnglish) "Workspace sections" else "أقسام مساحة العمل",
            19f, white, true
        ))
        if (husseinAiEnglish) {
            section("Project Manager", "Create projects, track progress, versions and history.")
            section("AI Project Analyst", "Analyze goals, requirements, scope and risks.")
            section("Software Engineering", "Apps, websites, databases, architecture and code.")
            section("Design Studio", "Brand identity, graphics, interfaces and visual assets.")
            section("Video & Film Studio", "Advertising videos, scripts, storyboards, films and series.")
            section("Animation Studio", "Cartoon characters, scenes and animation workflows.")
            section("Game Studio", "Game concepts, mechanics, levels, assets and builds.")
            section("Files & Deliverables", "Project files, previews, exports and build packages.")
            section("AI Conversation", "Context-aware discussion for the selected project.")
            section("Stages & Approvals", "Review each phase and approve before moving forward.")
        } else {
            section("إدارة المشاريع", "إنشاء المشاريع ومتابعة التقدم والإصدارات والسجل.")
            section("محلل الأفكار الذكي", "تحليل الأهداف والمتطلبات والنطاق والمخاطر.")
            section("هندسة البرمجيات", "التطبيقات والمواقع وقواعد البيانات والمعمارية والبرمجة.")
            section("استوديو التصميم", "الهويات البصرية والشعارات والواجهات والتصاميم.")
            section("استوديو الفيديو والأفلام", "الإعلانات والسيناريوهات والمشاهد والأفلام والمسلسلات.")
            section("استوديو الرسوم المتحركة", "الشخصيات الكارتونية والمشاهد والتحريك.")
            section("استوديو الألعاب", "أفكار الألعاب والمراحل والشخصيات والبرمجة والبناء.")
            section("الملفات والتسليمات", "ملفات المشروع والمعاينات والتصدير ونسخ البناء.")
            section("محادثة المساعد الذكي", "محادثة مرتبطة بالمشروع والمرحلة الحالية.")
            section("المراحل والموافقات", "مراجعة كل مرحلة والموافقة قبل الانتقال.")
        }

        val stageTitle = label(
            if (husseinAiEnglish) "Mandatory approval workflow" else "نظام الموافقات الإلزامي",
            18f, white, true
        )
        content.addView(stageTitle)
        content.addView(label(
            if (husseinAiEnglish)
                "1. Requirements  →  2. Design  →  3. Architecture  →  4. Creation  →  5. Testing  →  6. Delivery"
            else
                "١. تحليل المتطلبات ← ٢. التصميم ← ٣. المعمارية ← ٤. التنفيذ ← ٥. الاختبار ← ٦. التسليم",
            13f, muted
        ))
        content.addView(label(
            if (husseinAiEnglish)
                "No phase advances without your explicit approval. Specialist generation and build services will be marked unavailable until securely connected and tested."
            else
                "لن تنتقل أي مرحلة دون موافقتك الصريحة. ستظهر خدمات التوليد والبناء المتخصصة على أنها غير مفعّلة إلى أن يتم ربطها واختبارها بأمان.",
            12f, muted
        ))
        content.addView(close)
        scroll.addView(content)
        page.addView(scroll, android.widget.LinearLayout.LayoutParams(-1, 0, 1f))
        dialog.setContentView(page)
        dialog.window?.setBackgroundDrawableResource(android.R.color.transparent)
        dialog.show()
        dialog.window?.setLayout(
            android.view.ViewGroup.LayoutParams.MATCH_PARENT,
            android.view.ViewGroup.LayoutParams.MATCH_PARENT
        )
    }

'''
if source.count(marker) != 1:
    raise SystemExit("Could not uniquely locate method insertion point")
source = source.replace(marker, methods + marker, 1)
MAIN.write_text(source, encoding="utf-8")
print("Added the HUSSEIN AI entry button and dark bilingual full-screen workspace shell")
