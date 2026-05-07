from django.db import models


class TwilioConfig(models.Model):
    account_sid = models.CharField(max_length=64)
    auth_token_encrypted = models.TextField()
    from_number = models.CharField(max_length=20)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Twilio Configuration"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_config(cls):
        return cls.objects.filter(pk=1).first()


class TwilioApiKeyConfig(models.Model):
    account_sid = models.CharField(max_length=64)
    api_key_sid = models.CharField(max_length=64)
    api_key_secret_encrypted = models.TextField()
    from_number = models.CharField(max_length=20)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Twilio API Key Configuration"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_config(cls):
        return cls.objects.filter(pk=1).first()
