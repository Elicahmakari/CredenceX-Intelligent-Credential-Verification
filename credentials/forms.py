from pathlib import Path
from django import forms
from PIL import Image
from pypdf import PdfReader
from .models import Certificate

class CertificateUploadForm(forms.ModelForm):
    class Meta:
        model = Certificate
        fields = ["title", "institution_name", "awarding_country", "certificate_file"]
        labels = {
            "title": "Qualification or Certificate Title",
            "institution_name": "Awarding Institution",
            "awarding_country": "Awarding Country",
            "certificate_file": "Certificate File (PDF, JPG or PNG)",
        }

    def clean_certificate_file(self):
        uploaded = self.cleaned_data["certificate_file"]
        ext = Path(uploaded.name).suffix.lower()
        if ext not in {".pdf", ".jpg", ".jpeg", ".png"}:
            raise forms.ValidationError("Only PDF, JPG, JPEG and PNG files are allowed.")
        if uploaded.size > 10 * 1024 * 1024:
            raise forms.ValidationError("File must not exceed 10 MB.")
        try:
            uploaded.seek(0)
            if ext == ".pdf":
                if uploaded.read(5) != b"%PDF-":
                    raise forms.ValidationError("The uploaded file is not a valid PDF.")
                uploaded.seek(0)
                PdfReader(uploaded, strict=True)
            else:
                image = Image.open(uploaded)
                image.verify()
            uploaded.seek(0)
        except forms.ValidationError:
            raise
        except Exception:
            raise forms.ValidationError("The file could not be read or is damaged.")
        return uploaded

class EquivalencyCheckForm(forms.Form):
    target_country = forms.CharField(max_length=100, label="Country where you want to use this qualification")
