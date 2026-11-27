import uuid
from django.db import models
from django.contrib.auth.models import User

class Certificate(models.Model):
    STATUS_CHOICES = [
        ("submitted", "Submitted"),
        ("under_review", "Under Review"),
        ("verified", "Verified"),
        ("rejected", "Rejected"),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="certificates")
    title = models.CharField(max_length=200)
    institution_name = models.CharField(max_length=200)
    awarding_country = models.CharField(max_length=100)
    certificate_file = models.FileField(upload_to="certificates/")
    extracted_text = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="submitted")
    risk_score = models.PositiveSmallIntegerField(default=0)
    risk_flags = models.JSONField(default=list, blank=True)
    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    qr_code = models.ImageField(upload_to="qr_codes/", blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.user.username}"

class QualificationRule(models.Model):
    source_country = models.CharField(max_length=100)
    target_country = models.CharField(max_length=100)
    qualification_keyword = models.CharField(max_length=200)
    recognized_as = models.CharField(max_length=200)
    recognition_authority = models.CharField(max_length=200)
    evidence_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=False)
    last_reviewed = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.source_country} to {self.target_country}: {self.qualification_keyword}"

class EquivalencyCheck(models.Model):
    RESULT_CHOICES = [
        ("potential_match", "Potential Match - Official Review Required"),
        ("pending_review", "Pending Official Review"),
        ("no_rule", "No Recognition Rule Found"),
    ]
    certificate = models.ForeignKey(Certificate, on_delete=models.CASCADE, related_name="equivalency_checks")
    target_country = models.CharField(max_length=100)
    matched_rule = models.ForeignKey(QualificationRule, on_delete=models.SET_NULL, null=True, blank=True)
    result = models.CharField(max_length=30, choices=RESULT_CHOICES, default="pending_review")
    explanation = models.TextField(blank=True)
    checked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.certificate.title} - {self.target_country}"
