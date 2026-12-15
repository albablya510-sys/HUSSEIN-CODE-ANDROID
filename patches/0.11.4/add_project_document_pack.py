from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")
anchor = '                    java.io.File(projectDir, "TASKS.md").writeText(discovery.substringAfter(if (arabic) "## قائمة تنفيذ أولية" else "## Initial delivery checklist"), Charsets.UTF_8)'
if src.count(anchor) != 1:
    raise SystemExit("Could not uniquely locate TASKS.md creation")

addition = r'''
                    val docsDir = java.io.File(projectDir, "docs").apply { mkdirs() }
                    val requirementsDoc = if (arabic) """# متطلبات المشروع

## وصف المشروع
$cleanIdea

## نوع المشروع والمنصة
- النوع: $projectType
- المنصة: $platform
- المستخدمون: __AUDIENCE__

## المتطلبات الوظيفية
__FEATURES__

## المتطلبات غير الوظيفية
- الأمان والخصوصية.
- الأداء والاستقرار.
- سهولة الاستخدام وإمكانية الوصول.
- قابلية الصيانة والتوسع.

## قواعد القبول
- لكل متطلب اختبار واضح.
- لا تُعتمد ميزة قبل مراجعتها واختبارها.
- توثيق القرارات والتغييرات.
""".replace("__AUDIENCE__", audience.ifBlank { "غير محدد" })
                .replace("__FEATURES__", features.ifBlank { "تحدد وتوثق بعد جلسة تحليل المتطلبات." })
                else """# Project Requirements

## Project description
$cleanIdea

## Type and platform
- Type: $projectType
- Platform: $platform
- Users: __AUDIENCE__

## Functional requirements
__FEATURES__

## Non-functional requirements
- Security and privacy.
- Performance and reliability.
- Usability and accessibility.
- Maintainability and scalability.

## Acceptance rules
- Every requirement must have a clear test.
- No feature is accepted before review and testing.
- Decisions and changes must be documented.
""".replace("__AUDIENCE__", audience.ifBlank { "Not specified" })
                .replace("__FEATURES__", features.ifBlank { "To be defined and documented during requirements discovery." })

                    val architectureDoc = if (arabic) """# وثيقة المعمارية الأولية

## حالة الوثيقة
مسودة أولية؛ لا تعتبر القرارات التالية معتمدة قبل مراجعة المالك.

## المنصة
$platform

## تخزين البيانات
$storage

## المكونات المقترحة
- واجهة المستخدم.
- منطق الأعمال والخدمات.
- طبقة الوصول إلى البيانات.
- طبقة التكاملات الخارجية عند الحاجة.

## قرارات تحتاج اعتماداً
- إطار العمل ولغة البرمجة.
- قاعدة البيانات ومخططها.
- آلية المصادقة والصلاحيات.
- واجهات API والتكاملات.
- النسخ الاحتياطي والمراقبة.

## مبادئ الأمان
- أقل صلاحية لازمة.
- التحقق من المدخلات.
- عدم تضمين الأسرار أو مفاتيح الخدمات داخل التطبيق.
- حماية البيانات أثناء النقل والتخزين.
""" else """# Initial Architecture

## Document status
Draft only. The following decisions are not approved until reviewed by the project owner.

## Platform
$platform

## Data storage
$storage

## Proposed components
- User interface.
- Business logic and services.
- Data access layer.
- External integration layer when required.

## Decisions requiring approval
- Framework and programming language.
- Database and schema.
- Authentication and authorization.
- APIs and integrations.
- Backup and monitoring.

## Security principles
- Least privilege.
- Input validation.
- Never embed service secrets or private keys in the app.
- Protect data in transit and at rest.
"""

                    val testDoc = if (arabic) """# خطة الاختبار الأولية

## اختبارات الوظائف
- [ ] اختبار كل وظيفة أساسية بمدخلات صحيحة.
- [ ] اختبار المدخلات الفارغة وغير الصحيحة.
- [ ] اختبار حالات عدم توفر البيانات.

## اختبارات الصلاحيات والأمان
- [ ] التأكد من أن كل مستخدم يصل إلى بياناته المسموحة فقط.
- [ ] اختبار رفض العمليات غير المصرح بها.
- [ ] التأكد من عدم كشف المفاتيح والأسرار.

## اختبارات الأداء والاستقرار
- [ ] اختبار الاستخدام المتكرر.
- [ ] اختبار التعامل مع انقطاع الشبكة عند وجود اتصال خارجي.
- [ ] اختبار الاستعادة بعد الفشل.

## نتيجة الاختبار
توثق النتائج والأخطاء والإصلاحات قبل اعتماد الإصدار.
""" else """# Initial Test Plan

## Functional tests
- [ ] Test each core feature with valid inputs.
- [ ] Test empty and invalid inputs.
- [ ] Test empty-data states.

## Security and authorization
- [ ] Verify each user can access only permitted data.
- [ ] Verify unauthorized actions are rejected.
- [ ] Ensure secrets and private keys are not exposed.

## Performance and reliability
- [ ] Test repeated use.
- [ ] Test network interruption where integrations exist.
- [ ] Test recovery after failure.

## Test outcome
Record results, defects and fixes before approving a release.
"""

                    java.io.File(docsDir, "REQUIREMENTS.md").writeText(requirementsDoc, Charsets.UTF_8)
                    java.io.File(docsDir, "ARCHITECTURE.md").writeText(architectureDoc, Charsets.UTF_8)
                    java.io.File(docsDir, "TEST_PLAN.md").writeText(testDoc, Charsets.UTF_8)
                    java.io.File(projectDir, "README.md").writeText(
                        if (arabic) "# $projectName\n\n$cleanIdea\n\nراجع docs/ للمتطلبات والمعمارية وخطة الاختبار.\n"
                        else "# $projectName\n\n$cleanIdea\n\nSee docs/ for requirements, architecture and test plan.\n",
                        Charsets.UTF_8
                    )
'''
src = src.replace(anchor, anchor + "\n" + addition.rstrip(), 1)
main.write_text(src, encoding="utf-8")
print("Added generated requirements, architecture, test plan and README")
