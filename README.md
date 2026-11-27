# CredenceX

A Django prototype for cross-border credential record management.

## Features
- User registration and login (credential holder or institution)
- Certificate upload (PDF, JPG, JPEG, PNG; 10 MB limit)
- PDF text extraction and image OCR (Tesseract required for image OCR)
- Preliminary document risk indicators (not proof of fraud or authenticity)
- Configurable country-to-country qualification comparison rules
- QR code linking to a public record-status page
- Private digital credential wallet
- Django admin review tools

## Setup (Windows CMD)

```cmd
py -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/

## OCR setup
Install the Tesseract OCR application separately on Windows. The default expected path is:
`C:\Program Files\Tesseract-OCR\tesseract.exe`

If installed elsewhere, set the `TESSERACT_CMD` environment variable to the executable path.
Scanned PDFs are not OCR-processed in this starter version; PDFs with selectable text are extracted with pypdf.

## Important limitations
Automated risk checks are heuristic screening only and do not establish authenticity. Equivalency comparisons depend on rules entered and maintained by authorized administrators. A potential match is not official recognition. The QR page confirms the status of a CredenceX database record, not the authenticity of the source document.

Before production deployment, configure a secure environment-based Django secret key, DEBUG=False, HTTPS, secure cookies, malware scanning, private object storage, upload access controls, audit logging, rate limiting, backups, and real institution/recognition-authority verification integrations.
