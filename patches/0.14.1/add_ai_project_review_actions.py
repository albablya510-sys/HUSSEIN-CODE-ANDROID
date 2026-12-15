from pathlib import Path

path = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = path.read_text(encoding="utf-8")

anchor = """        val clear = Button(this).apply {
"""
insert = """        val reviewProject = Button(this).apply {
            text = if (husseinAiEnglish) "Review project" else "تحليل المشروع"
            isAllCaps = false
            setOnClickListener {
                input.setText(if (husseinAiEnglish)
                    "Review the selected project's source files. Identify architecture, bugs, security risks, missing tests, and prioritized improvements. Do not claim to edit files. Give file paths and concrete recommendations."
                else
                    "حلّل ملفات المشروع المحدد التي أرسلتها لك. راجع بنية المشروع واكتشف الأخطاء ومخاطر الأمان والاختبارات الناقصة. رتّب التحسينات حسب الأولوية، واذكر مسارات الملفات والأسباب. لا تدّعي أنك عدّلت الملفات.")
                input.setSelection(input.text.length)
            }
        }
        val explainCode = Button(this).apply {
            text = if (husseinAiEnglish) "Explain code" else "شرح الكود"
            isAllCaps = false
            setOnClickListener {
                input.setText(if (husseinAiEnglish)
                    "Explain the selected project's source files step by step. Describe the main components, data flow, and important functions."
                else
                    "اشرح ملفات المشروع المحدد خطوة بخطوة. وضّح المكونات الرئيسية وتدفق البيانات ووظيفة الدوال المهمة.")
                input.setSelection(input.text.length)
            }
        }
        val quickActions = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            addView(reviewProject, LinearLayout.LayoutParams(0, -2, 1f))
            addView(explainCode, LinearLayout.LayoutParams(0, -2, 1f))
        }
        page.addView(quickActions, matchWrap())

"""
if src.count(anchor) != 1:
    raise SystemExit("Could not find chat clear-button insertion point")
src = src.replace(anchor, insert + anchor, 1)
path.write_text(src, encoding="utf-8")
print("Added project review and code explanation quick actions")
