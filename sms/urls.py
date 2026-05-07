from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("api/credentials/", views.save_credentials, name="save_credentials"),
    path("api/send-test/", views.send_test_sms, name="send_test_sms"),
    path("api-key/", views.index_api_key, name="index_api_key"),
    path("api/credentials-api-key/", views.save_api_key_credentials, name="save_api_key_credentials"),
    path("api/send-test-api-key/", views.send_test_sms_api_key, name="send_test_sms_api_key"),
]
