from django.contrib import admin
from .models import Certificate, QualificationRule, EquivalencyCheck

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "institution_name", "awarding_country", "status", "risk_score", "uploaded_at")
    list_filter = ("status", "awarding_country", "uploaded_at")
    search_fields = ("title", "institution_name", "user__username")
    list_editable = ("status",)
    readonly_fields = ("extracted_text", "risk_score", "risk_flags", "public_id", "qr_code", "uploaded_at")

@admin.register(QualificationRule)
class QualificationRuleAdmin(admin.ModelAdmin):
    list_display = ("source_country", "target_country", "qualification_keyword", "recognized_as", "recognition_authority", "is_active")
    list_filter = ("source_country", "target_country", "is_active")
    search_fields = ("qualification_keyword", "recognized_as", "recognition_authority")

@admin.register(EquivalencyCheck)
class EquivalencyCheckAdmin(admin.ModelAdmin):
    list_display = ("certificate", "target_country", "result", "checked_at")
    list_filter = ("result", "target_country")
    readonly_fields = ("certificate", "target_country", "matched_rule", "result", "explanation", "checked_at")
