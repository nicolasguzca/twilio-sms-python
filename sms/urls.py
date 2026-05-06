from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("api/credentials/", views.save_credentials, name="save_credentials"),
    path("api/send-test/", views.send_test_sms, name="send_test_sms"),
]
