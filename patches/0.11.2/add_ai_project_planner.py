from pathlib import Path
import re

root = Path("hcl92/rev6work")
main = root / "app/src/main/java/com/husseincode/mobile/MainActivity.kt"
src = main.read_text(encoding="utf-8")

if "private fun createProjectPlanFromIdea" in src:
    raise SystemExit("AI project planner already applied")

anchor = '        content.addView(ideaInput, android.widget.LinearLayout.LayoutParams(-1, -2))'
if anchor not in src:
    raise SystemExit("Idea input anchor not found")

button = r'''
        val createPlanButton = Button(this).apply {
            text = if (husseinAiEnglish) "Turn idea into a project plan" else "حوّل الفكرة إلى خطة مشروع"
            isAllCaps = false
            setOnClickListener {
                val idea = ideaInput.text.toString().trim()
                if (idea.isBlank()) {
                    android.widget.Toast.makeText(this@MainActivity,
                        if (husseinAiEnglish) "Write your project idea first" else "اكتب فكرة المشروع أولاً",
                        android.widget.Toast.LENGTH_SHORT).show()
                } else {
                    createProjectPlanFromIdea(idea, dialog)
                }
            }
        }
        content.addView(createPlanButton, android.widget.LinearLayout.LayoutParams(-1, -2).apply {
            topMargin = 10
            bottomMargin = 12
        })
'''
src = src.replace(anchor, anchor + "\n" + button, 1)

method_anchor = '    private fun looksLikeWebProject(source: String): Boolean {'
if method_anchor not in src:
    raise SystemExit("Method insertion anchor not found")

method = r'''
    private fun createProjectPlanFromIdea(idea: String, parentDialog: android.app.Dialog) {
        val cleanIdea = idea.trim().replace(Regex("\\s+"), " ")
        val rawName = cleanIdea.take(32).replace(Regex("[^A-Za-z0-9_\\u0600-\\u06FF -]"), "")
            .trim().replace(Regex("[ -]+"), "_").trim('_')
        val baseName = (rawName.ifBlank { "مشروع_جديد" }).take(36)
        var projectName = baseName
        var suffix = 2
        while (java.io.File(projectsRoot(), projectName).exists()) {
            projectName = baseName + "_" + suffix
            suffix++
        }

        val arabic = !husseinAiEnglish
        val plan = if (arabic) {
            """# وثيقة تأسيس المشروع

## فكرة المشروع
$cleanIdea

## 1. الهدف
تحويل الفكرة إلى مشروع قابل للتنفيذ، مع تحديد المستخدمين المستهدفين والنتيجة الأساسية المتوقعة.

## 2. المستخدمون المستهدفون
- يحددون أثناء جلسة تحليل المتطلبات.
- توثيق صلاحيات كل فئة مستخدم قبل التصميم.

## 3. المتطلبات الوظيفية الأولية
- تحديد الوظائف الأساسية التي تحقق هدف المشروع.
- تحديد المدخلات والمخرجات لكل وظيفة.
- تحديد البحث والإشعارات والتقارير عند الحاجة.
- تحديد إدارة المستخدمين والصلاحيات إذا كان المشروع يتطلب حسابات.

## 4. المتطلبات غير الوظيفية
- الأمان وحماية البيانات.
- سهولة الاستخدام ودعم اللغة المطلوبة.
- الأداء والاستقرار والتعامل مع الأخطاء.
- النسخ الاحتياطي والاستعادة عند وجود بيانات مهمة.

## 5. الواجهات وتجربة المستخدم
- شاشة البداية والتنقل الرئيسي.
- الشاشات الأساسية لكل وظيفة.
- حالات التحميل والفراغ والخطأ والتأكيد.
- مراجعة التصميم قبل بدء التنفيذ.

## 6. البيانات والتكاملات
- تحديد الكيانات والحقول والعلاقات.
- تحديد مكان تخزين البيانات.
- تحديد واجهات API والخدمات الخارجية المطلوبة.
- لا توجد تكاملات خارجية مفعّلة تلقائياً؛ يجب تحديدها وربطها واختبارها.

## 7. مراحل التنفيذ والموافقة
1. تحليل المتطلبات وتثبيت النطاق.
2. تصميم تجربة المستخدم والواجهات.
3. تصميم المعمارية وقاعدة البيانات.
4. تنفيذ نسخة أولية.
5. الاختبارات الوظيفية والأمنية.
6. معالجة الملاحظات.
7. التسليم بعد موافقة المالك.

## 8. المخاطر والافتراضات
- تفاصيل المستخدمين والميزانية والمنصة المستهدفة غير محددة بعد.
- أي متطلب غير مؤكد يبقى سؤالاً مفتوحاً ولا يُعامل كقرار نهائي.
- تقييم مخاطر الخصوصية والأمان والتكاملات قبل الإطلاق.

## 9. معايير القبول
- تنفيذ الوظائف المتفق عليها دون أخطاء حرجة.
- نجاح اختبارات الصلاحيات وحماية البيانات.
- توثيق طريقة التشغيل والنسخ الاحتياطي.
- موافقة المالك على النسخة النهائية.

## 10. أسئلة تحتاج إجابة قبل التنفيذ
- ما المنصة المستهدفة: Android أم Web أم Windows أم أكثر من منصة؟
- من المستخدمون وما صلاحيات كل فئة؟
- هل يحتاج المشروع إلى تسجيل دخول أو دفع أو خرائط أو إشعارات؟
- هل البيانات محلية أم سحابية؟
- ما أهم ثلاث وظائف يجب أن تتوفر في الإصدار الأول؟

---
هذه وثيقة تأسيس أولية مولّدة محلياً من الفكرة المدخلة. ليست تحليلاً ذكياً متصلاً بخدمة خارجية، ويجب مراجعتها واعتمادها قبل التنفيذ.
"""
        } else {
            """# Project Initiation Brief

## Project idea
$cleanIdea

## 1. Objective
Turn the idea into an implementable project by defining target users and the intended outcome.

## 2. Target users
- Identify during requirements discovery.
- Document each user role and permission before design.

## 3. Initial functional requirements
- Identify core capabilities that directly serve the project objective.
- Define inputs and outputs for each capability.
- Identify search, notifications and reporting where relevant.
- Define account and permission management if authentication is required.

## 4. Non-functional requirements
- Security and data protection.
- Usability and required language support.
- Performance, reliability and error handling.
- Backup and restore when important data is stored.

## 5. UI and user experience
- Landing screen and primary navigation.
- Main screens for each capability.
- Loading, empty, error and confirmation states.
- Review and approve the design before implementation.

## 6. Data and integrations
- Define entities, fields and relationships.
- Choose data storage.
- Identify required APIs and external services.
- No external integrations are enabled automatically; each must be configured and tested.

## 7. Delivery stages and approvals
1. Requirements discovery and scope approval.
2. UX and interface design.
3. Architecture and data model.
4. Working prototype.
5. Functional and security testing.
6. Issue resolution.
7. Delivery after owner approval.

## 8. Risks and assumptions
- Users, budget and target platform are not yet specified.
- Unconfirmed requirements remain open questions, not final decisions.
- Review privacy, security and integration risks before release.

## 9. Acceptance criteria
- Agreed capabilities work without critical defects.
- Permission and data-protection tests pass.
- Operation and backup procedures are documented.
- Owner approves the final build.

## 10. Questions before implementation
- Target platform: Android, Web, Windows or multiple?
- Who are the users and what can each role do?
- Are login, payments, maps or notifications required?
- Is data local or cloud-based?
- What are the three must-have features for version one?

---
This is a locally generated initial brief based on the entered idea. It is not connected to an external AI service and must be reviewed and approved before implementation.
"""
        }

        val preview = android.widget.TextView(this).apply {
            text = plan
            textSize = 14f
            setTextColor(android.graphics.Color.WHITE)
            setPadding(18, 14, 18, 14)
        }
        val previewScroll = android.widget.ScrollView(this).apply {
            addView(preview)
        }
        AlertDialog.Builder(this)
            .setTitle(if (arabic) "مراجعة خطة المشروع" else "Review project plan")
            .setView(previewScroll)
            .setPositiveButton(if (arabic) "إنشاء المشروع وحفظ الخطة" else "Create project and save plan") { _, _ ->
                val projectDir = java.io.File(projectsRoot(), projectName)
                try {
                    if (!projectDir.mkdirs()) throw java.io.IOException("Could not create project folder")
                    java.io.File(projectDir, "PROJECT_PLAN.md").writeText(plan, Charsets.UTF_8)
                    java.io.File(projectDir, "IDEA.txt").writeText(cleanIdea + "\n", Charsets.UTF_8)
                    getPreferences(MODE_PRIVATE).edit().putString("selected_project", projectName).apply()
                    parentDialog.dismiss()
                    android.widget.Toast.makeText(this, if (arabic) "تم إنشاء المشروع وحفظ الخطة" else "Project and plan created", android.widget.Toast.LENGTH_LONG).show()
                    showProjectFiles(projectDir)
                } catch (e: Exception) {
                    projectDir.deleteRecursively()
                    android.widget.Toast.makeText(this, (if (arabic) "تعذر إنشاء المشروع: " else "Could not create project: ") + (e.message ?: ""), android.widget.Toast.LENGTH_LONG).show()
                }
            }
            .setNegativeButton(if (arabic) "رجوع للتعديل" else "Back to edit", null)
            .show()
    }

'''
src = src.replace(method_anchor, method + method_anchor, 1)
main.write_text(src, encoding="utf-8")

gradle = root / "app/build.gradle"
g = gradle.read_text(encoding="utf-8")
g = g.replace("versionCode 9", "versionCode 10").replace("versionName '0.11.1'", "versionName '0.11.2'")
gradle.write_text(g, encoding="utf-8")
print("Applied HUSSEIN AI project planner 0.11.2")
