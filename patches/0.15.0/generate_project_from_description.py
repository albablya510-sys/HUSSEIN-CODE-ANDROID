from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")

method_sig = "    private fun showLiveHusseinAiChat(initialPrompt: String? = null) {"
if src.count(method_sig) != 1:
    raise SystemExit("Expected live AI chat method exactly once")

anchor = """        val actions = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }"""
addition = r'''
        val projectGeneratorButton = Button(this).apply {
            text = if (husseinAiEnglish) "Generate a project from description" else "مولّد مشروع بالوصف"
            isAllCaps = false
            setOnClickListener {
                val generatorPanel = LinearLayout(this@MainActivity).apply {
                    orientation = LinearLayout.VERTICAL
                    setPadding(dp(18), dp(10), dp(18), dp(4))
                }
                val typeLabel = TextView(this@MainActivity).apply {
                    text = if (husseinAiEnglish) "Project type" else "نوع المشروع"
                    setTextColor(0xFFFFFFFF.toInt())
                    textSize = 14f
                }
                generatorPanel.addView(typeLabel, matchWrap())
                val types = if (husseinAiEnglish) arrayOf(
                    "Android application", "Web application", "Windows desktop app",
                    "Game", "Image-generation application/code", "Video-generation application/code",
                    "General software / API"
                ) else arrayOf(
                    "تطبيق أندرويد", "تطبيق ويب وموقع", "برنامج ويندوز",
                    "لعبة إلكترونية", "برنامج أو كود لتوليد الصور", "برنامج أو كود لتوليد الفيديو",
                    "برنامج عام أو واجهة API"
                )
                val typeSpinner = android.widget.Spinner(this@MainActivity).apply {
                    adapter = android.widget.ArrayAdapter(
                        this@MainActivity,
                        android.R.layout.simple_spinner_dropdown_item,
                        types
                    )
                }
                generatorPanel.addView(typeSpinner, matchWrap())
                val descriptionLabel = TextView(this@MainActivity).apply {
                    text = if (husseinAiEnglish) "Describe exactly what you want" else "اكتب وصفك بالتفصيل: شنو تريد يسوي المشروع؟"
                    setTextColor(0xFFFFFFFF.toInt())
                    textSize = 14f
                    setPadding(0, dp(12), 0, dp(4))
                }
                generatorPanel.addView(descriptionLabel, matchWrap())
                val descriptionInput = EditText(this@MainActivity).apply {
                    hint = if (husseinAiEnglish)
                        "Features, screens, users, design, platform, integrations..."
                    else
                        "مثلاً: تطبيق إدارة توصيل، تسجيل دخول، طلبات، مندوبين، تقارير، قاعدة بيانات..."
                    setTextColor(0xFFFFFFFF.toInt())
                    setHintTextColor(0xFF9AAABD.toInt())
                    minLines = 5
                    maxLines = 9
                    gravity = Gravity.TOP or Gravity.START
                    setPadding(dp(12), dp(10), dp(12), dp(10))
                    background = android.graphics.drawable.GradientDrawable().apply {
                        setColor(0xFF172235.toInt())
                        cornerRadius = dp(12).toFloat()
                    }
                }
                generatorPanel.addView(descriptionInput, LinearLayout.LayoutParams(-1, -2))
                val scrollPanel = ScrollView(this@MainActivity).apply { addView(generatorPanel) }
                android.app.AlertDialog.Builder(this@MainActivity)
                    .setTitle(if (husseinAiEnglish) "AI Project Generator" else "مولّد المشاريع الذكي")
                    .setView(scrollPanel)
                    .setNegativeButton(if (husseinAiEnglish) "Cancel" else "إلغاء", null)
                    .setPositiveButton(if (husseinAiEnglish) "Generate with HUSSEIN AI" else "ولّد المشروع بالذكاء الاصطناعي") { _, _ ->
                        val brief = descriptionInput.text.toString().trim()
                        if (brief.isBlank()) {
                            android.widget.Toast.makeText(
                                this@MainActivity,
                                if (husseinAiEnglish) "Enter a project description first" else "اكتب وصف المشروع أولاً",
                                android.widget.Toast.LENGTH_LONG
                            ).show()
                            return@setPositiveButton
                        }
                        val selectedType = typeSpinner.selectedItem?.toString() ?: types[0]
                        val structuredPrompt = if (husseinAiEnglish) """
You are HUSSEIN CODE's senior software and creative project generator.
Create a detailed, implementation-focused project from this user brief.
PROJECT TYPE: $selectedType
USER BRIEF:
$brief

REQUIREMENTS:
1. First state assumptions and any critical missing requirement. Ask concise questions only if a safe, coherent implementation is impossible; otherwise proceed using clearly stated defaults.
2. Define target platform, language, framework, architecture, dependencies, data model, screens, user flows, permissions, error handling, and security.
3. Produce a complete project directory tree.
4. Output every required source/configuration file in full. Before each fenced code block write exactly: FILE: relative/path.ext . Use one correctly tagged code block per file. Never use placeholders such as "...", "implementation omitted", or pseudo-code for core functionality.
5. Include setup, build, run, and test instructions plus acceptance tests.
6. Keep secrets out of source code; use environment variables or secure server-side configuration.
7. For image/video generation projects, produce working integration code and clearly name the required provider/API, credentials configuration, costs/limits, and unavailable capabilities. Do not claim to have generated a real image or video unless an enabled generation tool actually did so.
8. Prefer a runnable minimum viable project, then list optional enhancements separately.
9. Do not modify or claim to modify the user's existing project. This is a proposal for a new project pending review.
""" else """
أنت مهندس البرمجيات ومولّد المشاريع الرئيسي في HUSSEIN CODE.
حوّل وصف المستخدم إلى مشروع برمجي قابل للتنفيذ، وليس مجرد شرح نظري.
نوع المشروع: $selectedType
وصف المستخدم:
$brief

المتطلبات الإلزامية:
١. اذكر الافتراضات وأي متطلبات ناقصة مهمة. اسأل أسئلة مختصرة فقط إذا كان التنفيذ الآمن والمتماسك مستحيلاً؛ وإلا استخدم افتراضات واضحة وابدأ.
٢. حدد المنصة واللغة وإطار العمل والمعمارية والمكتبات وقاعدة البيانات والواجهات وتدفق الاستخدام والصلاحيات ومعالجة الأخطاء والأمان.
٣. أنشئ شجرة كاملة لمجلدات وملفات المشروع.
٤. اكتب محتوى كل ملف مطلوب بالكامل. قبل كل كتلة كود اكتب بالضبط: FILE: relative/path.ext ثم ضع محتوى الملف داخل كتلة كود محددة باللغة الصحيحة. ممنوع استخدام (...) أو عبارة تم حذف التنفيذ أو كود وهمي للوظائف الأساسية.
٥. أضف تعليمات التثبيت والبناء والتشغيل والاختبار، واختبارات قبول واضحة.
٦. لا تضع مفاتيح سرية داخل الكود؛ استخدم متغيرات بيئة أو إعداداً آمناً على الخادم.
٧. بمشاريع توليد الصور والفيديو، أنشئ كود تكامل فعلي وحدد مزود الخدمة أو API المطلوب وطريقة إعداد المفاتيح والتكاليف والقيود. لا تدّعِ إنشاء صورة أو فيديو فعلياً ما لم تكن أداة التوليد متصلة ونفذت ذلك فعلاً.
٨. ابدأ بنسخة أولية قابلة للتشغيل MVP ثم اذكر التحسينات الاختيارية بشكل منفصل.
٩. لا تعدّل المشروع الحالي ولا تدّعِ أنك عدّلته. هذا مقترح مشروع جديد ينتظر المراجعة.
"""
                        input.setText(structuredPrompt.trim())
                        input.setSelection(input.text.length)
                        send.postDelayed({ if (dialog.isShowing && send.isEnabled) send.performClick() }, 150)
                    }
                    .show()
            }
        }
        page.addView(projectGeneratorButton, LinearLayout.LayoutParams(-1, -2).apply {
            topMargin = dp(8)
            bottomMargin = dp(6)
        })
'''
if src.count(anchor) != 1:
    raise SystemExit("Could not find unique chat action row insertion point")
src = src.replace(anchor, addition + "\n" + anchor, 1)
main.write_text(src, encoding="utf-8")
print("Added structured natural-language project generator to HUSSEIN AI chat")
