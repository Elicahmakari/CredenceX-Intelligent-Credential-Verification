from django.urls import path
from . import views

urlpatterns = [
    path("upload/", views.upload_certificate, name="upload_certificate"),
    path("my-certificates/", views.my_certificates, name="my_certificates"),
    path("wallet/", views.wallet_view, name="wallet"),
    path("certificate/<int:certificate_id>/", views.certificate_detail, name="certificate_detail"),
    path("certificate/<int:certificate_id>/equivalency/", views.equivalency_view, name="equivalency"),
    path("verify/<uuid:public_id>/", views.public_verify, name="public_verify"),
]
