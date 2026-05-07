import json
import re

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

from .crypto import encrypt, decrypt
from .models import TwilioConfig, TwilioApiKeyConfig

E164_RE = re.compile(r"^\+1\d{10}$")


@ensure_csrf_cookie
def index(request):
    config = TwilioConfig.get_config()
    ctx = {"account_sid": "", "auth_token": "", "from_number": ""}
    if config:
        ctx["account_sid"] = config.account_sid
        ctx["from_number"] = config.from_number
        try:
            ctx["auth_token"] = decrypt(config.auth_token_encrypted)
        except Exception:
            ctx["auth_token"] = ""
    return render(request, "sms/index.html", ctx)


@require_POST
def save_credentials(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "Invalid JSON"}, status=400)

    account_sid = data.get("account_sid", "").strip()
    auth_token = data.get("auth_token", "").strip()
    from_number = data.get("from_number", "").strip()

    if not account_sid or not auth_token or not from_number:
        return JsonResponse({"success": False, "error": "All fields are required"}, status=400)
    if not account_sid.startswith("AC"):
        return JsonResponse({"success": False, "error": "Account SID must start with 'AC'"}, status=400)
    if not E164_RE.match(from_number):
        return JsonResponse({"success": False, "error": "Phone number must be in E.164 format (e.g. +15551234567)"}, status=400)

    try:
        encrypted = encrypt(auth_token)
    except Exception as e:
        return JsonResponse({"success": False, "error": f"Encryption error: {e}"}, status=500)

    TwilioConfig(
        account_sid=account_sid,
        auth_token_encrypted=encrypted,
        from_number=from_number,
    ).save()

    return JsonResponse({"success": True})


@require_POST
def send_test_sms(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "Invalid JSON"}, status=400)

    to_number = data.get("to_number", "").strip()
    if not to_number:
        return JsonResponse({"success": False, "error": "Recipient phone number is required"}, status=400)

    config = TwilioConfig.get_config()
    if not config:
        return JsonResponse({"success": False, "error": "No credentials saved. Please save your Twilio credentials first."}, status=400)

    try:
        auth_token = decrypt(config.auth_token_encrypted)
    except Exception as e:
        return JsonResponse({"success": False, "error": f"Could not decrypt auth token: {e}"}, status=500)

    try:
        client = Client(config.account_sid, auth_token)
        message = client.messages.create(
            body="Test SMS from your Twilio config tool.",
            to=to_number,
            from_=config.from_number,
        )
        debug = {
            "sid": message.sid,
            "status": message.status,
            "to": message.to,
            "from": message.from_,
            "direction": message.direction,
            "error_code": message.error_code,
            "error_message": message.error_message,
            "price": message.price,
            "price_unit": message.price_unit,
            "date_created": str(message.date_created),
        }
        failed = message.status in ("failed", "undelivered") or message.error_code
        return JsonResponse({"success": not failed, "debug": debug})
    except TwilioRestException as e:
        return JsonResponse({
            "success": False,
            "error": e.msg,
            "debug": {"twilio_code": e.code, "status": e.status, "details": e.details},
        }, status=400)
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


# --- API Key auth screens ---

@ensure_csrf_cookie
def index_api_key(request):
    config = TwilioApiKeyConfig.get_config()
    ctx = {"account_sid": "", "api_key_sid": "", "api_key_secret": "", "from_number": ""}
    if config:
        ctx["account_sid"] = config.account_sid
        ctx["api_key_sid"] = config.api_key_sid
        ctx["from_number"] = config.from_number
        try:
            ctx["api_key_secret"] = decrypt(config.api_key_secret_encrypted)
        except Exception:
            ctx["api_key_secret"] = ""
    return render(request, "sms/index_api_key.html", ctx)


@require_POST
def save_api_key_credentials(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "Invalid JSON"}, status=400)

    account_sid = data.get("account_sid", "").strip()
    api_key_sid = data.get("api_key_sid", "").strip()
    api_key_secret = data.get("api_key_secret", "").strip()
    from_number = data.get("from_number", "").strip()

    if not account_sid or not api_key_sid or not api_key_secret or not from_number:
        return JsonResponse({"success": False, "error": "All fields are required"}, status=400)
    if not account_sid.startswith("AC"):
        return JsonResponse({"success": False, "error": "Account SID must start with 'AC'"}, status=400)
    if not api_key_sid.startswith("SK"):
        return JsonResponse({"success": False, "error": "API Key SID must start with 'SK'"}, status=400)
    if not E164_RE.match(from_number):
        return JsonResponse({"success": False, "error": "Phone number must be in E.164 format (e.g. +15551234567)"}, status=400)

    try:
        encrypted = encrypt(api_key_secret)
    except Exception as e:
        return JsonResponse({"success": False, "error": f"Encryption error: {e}"}, status=500)

    TwilioApiKeyConfig(
        account_sid=account_sid,
        api_key_sid=api_key_sid,
        api_key_secret_encrypted=encrypted,
        from_number=from_number,
    ).save()

    return JsonResponse({"success": True})


@require_POST
def send_test_sms_api_key(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "Invalid JSON"}, status=400)

    to_number = data.get("to_number", "").strip()
    if not to_number:
        return JsonResponse({"success": False, "error": "Recipient phone number is required"}, status=400)

    config = TwilioApiKeyConfig.get_config()
    if not config:
        return JsonResponse({"success": False, "error": "No API key credentials saved. Please save your credentials first."}, status=400)

    try:
        api_key_secret = decrypt(config.api_key_secret_encrypted)
    except Exception as e:
        return JsonResponse({"success": False, "error": f"Could not decrypt API key secret: {e}"}, status=500)

    try:
        client = Client(config.api_key_sid, api_key_secret, config.account_sid)
        message = client.messages.create(
            body="Test SMS from your Twilio config tool (API Key auth).",
            to=to_number,
            from_=config.from_number,
        )
        debug = {
            "sid": message.sid,
            "status": message.status,
            "to": message.to,
            "from": message.from_,
            "direction": message.direction,
            "error_code": message.error_code,
            "error_message": message.error_message,
            "price": message.price,
            "price_unit": message.price_unit,
            "date_created": str(message.date_created),
            "auth_method": "api_key",
            "api_key_sid": config.api_key_sid,
        }
        failed = message.status in ("failed", "undelivered") or message.error_code
        return JsonResponse({"success": not failed, "debug": debug})
    except TwilioRestException as e:
        return JsonResponse({
            "success": False,
            "error": e.msg,
            "debug": {"twilio_code": e.code, "status": e.status, "details": e.details},
        }, status=400)
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)
