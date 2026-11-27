
import os
import re
from io import BytesIO
from pathlib import Path

import qrcode
import pytesseract
from PIL import Image
from pypdf import PdfReader

from django.core.files.base import ContentFile
from django.urls import reverse

from .models import QualificationRule


def extract_certificate_text(file_path):
    ext = Path(file_path).suffix.lower()

    if ext == ".pdf":
        reader = PdfReader(file_path)
        return "\n".join(
            page.extract_text() or "" for page in reader.pages
        )

    if ext in {".jpg", ".jpeg", ".png"}:
        command = os.environ.get("TESSERACT_CMD")

        if command:
            pytesseract.pytesseract.tesseract_cmd = command
        elif Path(
            r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        ).exists():
            pytesseract.pytesseract.tesseract_cmd = (
                r"C:\Program Files\Tesseract-OCR\tesseract.exe"
            )

        return pytesseract.image_to_string(Image.open(file_path))

    return ""


def analyze_certificate(certificate):
    text = certificate.extracted_text or ""
    normalized = text.lower()

    score = 0
    flags = []

    if len(text.strip()) < 80:
        score += 25
        flags.append(
            "Very little readable text was extracted; inspect the document manually."
        )

    for term in (
        "sample certificate",
        "specimen",
        "fake certificate",
        "template document",
        "not valid",
    ):
        if term in normalized:
            score += 30
            flags.append(
                f"Potentially concerning wording found: {term!r}."
            )

    if not certificate.institution_name.strip():
        score += 10
        flags.append("Awarding institution was not provided.")

    if not certificate.awarding_country.strip():
        score += 10
        flags.append("Awarding country was not provided.")

    if not re.search(r"\b(19|20)\d{2}\b", text):
        score += 10
        flags.append("No four-digit year was detected in extracted text.")

    certificate.risk_score = min(score, 100)
    certificate.risk_flags = flags

    certificate.save(
        update_fields=["risk_score", "risk_flags"]
    )

    return certificate.risk_score, flags


def generate_certificate_qr(certificate, request):
    path = reverse(
        "public_verify",
        args=[str(certificate.public_id)]
    )

    url = request.build_absolute_uri(path)

    qr = qrcode.make(url)
    buffer = BytesIO()

    qr.save(buffer, format="PNG")

    certificate.qr_code.save(
        f"credential-{certificate.public_id}.png",
        ContentFile(buffer.getvalue()),
        save=True,
    )

    return url


def check_equivalency(certificate, target_country):
    rules = QualificationRule.objects.filter(
        source_country__iexact=certificate.awarding_country,
        target_country__iexact=target_country,
        is_active=True,
    )

    title = certificate.title.casefold()

    rule = next(
        (
            item for item in rules
            if item.qualification_keyword.casefold() in title
        ),
        None,
    )

    if rule:
        result = "potential_match"

        explanation = (
            f"A configured comparison was found: "
            f"{rule.qualification_keyword} may correspond to "
            f"{rule.recognized_as}. The listed authority is "
            f"{rule.recognition_authority}. "
            "This is not an official recognition decision."
        )

    else:
        result = "no_rule"
        rule = None

        explanation = (
            "No active matching recognition rule was found. "
            "Contact the relevant recognition authority for "
            "an official assessment."
        )

    return rule, result, explanation
