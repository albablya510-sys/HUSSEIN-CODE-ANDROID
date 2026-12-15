from pathlib import Path

path = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = path.read_text(encoding="utf-8")

# Confirm hidden directories are excluded by the hardened 0.14.3 context filter.
if 'relative.any { it.toString().startsWith(".") }' not in src and '!selectedDir.toPath().relativize(file.toPath()).any { it.toString().startsWith(".") }' not in src:
    old_filter = '!name.startsWith(".") && name !in blockedNames &&'
    new_filter = '!selectedDir.toPath().relativize(file.toPath()).any { it.toString().startsWith(".") } && name !in blockedNames &&'
    if src.count(old_filter) != 1:
        raise SystemExit("Could not verify hidden-directory exclusion in AI context")
    src = src.replace(old_filter, new_filter, 1)

anchor = '        page.addView(quickActions, matchWrap())'
insert = r'''
        val securityReview = Button(this).apply {
            text = if (husseinAiEnglish) "Security review" else "فحص أمان المشروع"
            isAllCaps = false
            setOnClickListener {
                input.setText(if (husseinAiEnglish)
                    """Perform a focused security review of the selected project context. Report only findings supported by the supplied code. For each finding include: severity (Critical/High/Medium/Low/Info), file path, exact evidence or a short quoted snippet, why it matters, and a concrete remediation. Check authentication/authorization, exposed secrets, unsafe SQL, insecure network transport, WebView configuration, file handling, input validation, and sensitive logging. Separate confirmed findings from potential risks. Do not reproduce secret values; redact them. Do not claim to have run tests or changed files. Finish with a prioritized action list."""
                else
                    """نفّذ فحصاً أمنياً مركزاً للمشروع المحدد اعتماداً على الملفات المرسلة فقط. لا تذكر إلا النتائج التي يدعمها الكود الظاهر. لكل ملاحظة اذكر: مستوى الخطورة (حرج/عالٍ/متوسط/منخفض/معلومة)، مسار الملف، دليل واضح أو مقطع قصير، سبب الخطورة، وطريقة المعالجة. افحص المصادقة والصلاحيات، الأسرار المكشوفة، SQL غير الآمن، الاتصال غير المشفر، إعدادات WebView، التعامل مع الملفات، التحقق من المدخلات، وتسجيل البيانات الحساسة. افصل الثغرات المؤكدة عن المخاطر المحتملة. لا تعرض قيمة أي مفتاح أو سر؛ اخفِها. لا تدّعِ أنك شغّلت اختبارات أو عدّلت ملفات. اختم بقائمة إصلاحات مرتبة حسب الأولوية.""")
                input.setSelection(input.text.length)
            }
        }
        page.addView(securityReview, matchWrap())
'''
if src.count(anchor) != 1:
    raise SystemExit("Could not find AI quick-actions insertion point exactly once")
src = src.replace(anchor, anchor + "\n" + insert, 1)

path.write_text(src, encoding="utf-8")
print("Added evidence-based AI security review and excluded hidden-directory files from AI context")
