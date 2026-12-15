from pathlib import Path

main = Path("hcl92/rev6work/app/src/main/java/com/husseincode/mobile/MainActivity.kt")
src = main.read_text(encoding="utf-8")

needle = '            java.io.File(project, "docs/DATA_MODEL.md").writeText(dataModel, Charsets.UTF_8)'
if src.count(needle) != 1:
    raise SystemExit("Could not uniquely locate data model write")

addition = r'''
            val schemaDraft = buildString {
                append(if (arabic) "# مسودة مخطط قاعدة البيانات\n\n" else "# Database Schema Draft\n\n")
                append(if (arabic) "تنبيه: هذا مخطط مبدئي توضيحي فقط. لا تنفذه قبل مراجعة أسماء الحقول والعلاقات والصلاحيات ومتطلبات العمل.\n\n" else "Warning: This is an illustrative draft only. Do not execute before reviewing fields, relationships, permissions and business rules.\n\n")
                candidateEntities.forEachIndexed { entityIndex, entity ->
                    val table = when {
                        entity.contains("المستخدمون") || entity.contains("Users") -> "users"
                        entity.contains("الطلبات") || entity.contains("Orders") -> "orders"
                        entity.contains("المنتجات") || entity.contains("Products") -> "products"
                        entity.contains("المدفوعات") || entity.contains("Payments") -> "payments"
                        else -> "project_entity_" + (entityIndex + 1)
                    }
                    append("## " + entity + "\n\n")
                    append("SQL DRAFT:\n")
                    append("CREATE TABLE " + table + " (\n")
                    append("  id TEXT PRIMARY KEY,\n")
                    append("  name TEXT,\n")
                    append("  description TEXT,\n")
                    append("  status TEXT,\n")
                    append("  created_at TIMESTAMP NOT NULL,\n")
                    append("  updated_at TIMESTAMP NOT NULL\n")
                    append(");\n\n")
                    append(if (arabic) "الحقول name وdescription وstatus افتراضية ويجب استبدالها بما يناسب الكيان. لا توجد علاقات أو قيود أعمال مؤكدة بعد.\n\n" else "The name, description and status fields are placeholders and must be replaced for this entity. No business relationships or constraints are confirmed yet.\n\n")
                }
                append(if (arabic) "## قرارات مطلوبة قبل التنفيذ\n- اختيار محرك قاعدة البيانات.\n- تعريف العلاقات والمفاتيح الخارجية.\n- تحديد قواعد التفرد والفهارس.\n- تحديد مالك السجل وسياسات الوصول.\n- تحديد الحذف المنطقي والاحتفاظ بالبيانات.\n- إعداد ترحيلات schema واختبارها على بيئة تجريبية.\n" else "## Decisions required before implementation\n- Select the database engine.\n- Define relationships and foreign keys.\n- Define uniqueness rules and indexes.\n- Define record ownership and access policies.\n- Define soft deletion and retention.\n- Prepare and test schema migrations in a staging environment.\n")
            }
            val userFlows = buildString {
                append(if (arabic) "# مسارات الاستخدام الأولية\n\n" else "# Initial User Flows\n\n")
                append(if (arabic) "## المسار العام\n1. فتح التطبيق.\n2. تسجيل الدخول إذا كان مطلوباً.\n3. الوصول إلى لوحة التحكم.\n4. اختيار وظيفة.\n5. إدخال البيانات والتحقق منها.\n6. مراجعة النتيجة وتأكيد الحفظ.\n7. عرض رسالة نجاح أو خطأ واضحة.\n\n## حالات يجب تصميمها\n- تحميل البيانات.\n- عدم وجود بيانات.\n- فشل الاتصال.\n- عدم امتلاك الصلاحية.\n- إدخال غير صالح.\n- نجاح الحفظ والتراجع عند الحاجة.\n\nهذه مسارات عامة تحتاج تخصيصاً وفق المستخدمين والوظائف المعتمدة.\n" else "## General flow\n1. Open the app.\n2. Authenticate if required.\n3. Reach the dashboard.\n4. Select a capability.\n5. Enter and validate data.\n6. Review and confirm saving.\n7. Show a clear success or error state.\n\n## States to design\n- Loading.\n- Empty data.\n- Connection failure.\n- Permission denied.\n- Invalid input.\n- Save success and recovery where needed.\n\nThese are generic flows and must be tailored to approved users and features.\n")
            }
            java.io.File(project, "docs/DATABASE_SCHEMA_DRAFT.md").writeText(schemaDraft, Charsets.UTF_8)
            java.io.File(project, "docs/USER_FLOWS.md").writeText(userFlows, Charsets.UTF_8)
'''
src = src.replace(needle, needle + "\n" + addition.rstrip(), 1)
main.write_text(src, encoding="utf-8")
print("Added database schema draft and user-flow blueprint")
