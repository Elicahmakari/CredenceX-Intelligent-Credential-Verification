from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import CertificateUploadForm, EquivalencyCheckForm
from .models import Certificate, EquivalencyCheck
from .services import extract_certificate_text, analyze_certificate, generate_certificate_qr, check_equivalency

@login_required
def upload_certificate(request):
    if request.method == "POST":
        form = CertificateUploadForm(request.POST, request.FILES)
        if form.is_valid():
            certificate = form.save(commit=False)
            certificate.user = request.user
            certificate.save()
            try:
                certificate.extracted_text = extract_certificate_text(certificate.certificate_file.path)
                certificate.save(update_fields=["extracted_text"])
            except Exception:
                messages.warning(request, "Upload succeeded, but text extraction failed. Manual review is required.")
            analyze_certificate(certificate)
            try:
                generate_certificate_qr(certificate, request)
            except Exception:
                messages.warning(request, "QR generation failed; an administrator should investigate.")
            messages.success(request, "Certificate uploaded and preliminary screening completed.")
            return redirect("certificate_detail", certificate_id=certificate.pk)
    else:
        form = CertificateUploadForm()
    return render(request, "credentials/upload.html", {"form": form})

@login_required
def my_certificates(request):
    items = Certificate.objects.filter(user=request.user).order_by("-uploaded_at")
    return render(request, "credentials/my_certificates.html", {"certificates": items})

@login_required
def certificate_detail(request, certificate_id):
    item = get_object_or_404(Certificate, pk=certificate_id, user=request.user)
    return render(request, "credentials/detail.html", {"certificate": item})

@login_required
def wallet_view(request):
    items = Certificate.objects.filter(user=request.user).order_by("-uploaded_at")
    return render(request, "credentials/wallet.html", {"certificates": items})

@login_required
def equivalency_view(request, certificate_id):
    certificate = get_object_or_404(Certificate, pk=certificate_id, user=request.user)
    if request.method == "POST":
        form = EquivalencyCheckForm(request.POST)
        if form.is_valid():
            target = form.cleaned_data["target_country"].strip()
            rule, result, explanation = check_equivalency(certificate, target)
            check = EquivalencyCheck.objects.create(
                certificate=certificate,
                target_country=target,
                matched_rule=rule,
                result=result,
                explanation=explanation,
            )
            return render(request, "credentials/equivalency_result.html", {"certificate": certificate, "check": check})
    else:
        form = EquivalencyCheckForm()
    return render(request, "credentials/equivalency.html", {"certificate": certificate, "form": form})

def public_verify(request, public_id):
    certificate = get_object_or_404(Certificate, public_id=public_id)
    return render(request, "credentials/public_verify.html", {"certificate": certificate})
