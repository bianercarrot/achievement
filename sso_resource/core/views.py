from django.http import JsonResponse
from django.shortcuts import render

from .auth import forbidden_response, require_auth, require_role, unauthorized_response


@require_auth
def profile(request):
    payload = request.jwt_payload
    data = {
        "username": payload.get("sub"),
        "role": payload.get("role"),
        "claims": payload,
    }
    return JsonResponse(data)


@require_role("admin")
def admin_data(request):
    payload = request.jwt_payload
    data = {
        "message": "Admin-only data",
        "requested_by": payload.get("sub"),
    }
    return JsonResponse(data)


def ui_check(request):
    payload = getattr(request, "jwt_payload", None)
    is_authenticated = payload is not None
    role = payload.get("role") if payload else None
    username = payload.get("sub") if payload else None

    accessible = []
    if is_authenticated:
        accessible.append("/api/profile")
        if role == "admin":
            accessible.append("/api/admin")

    context = {
        "is_authenticated": is_authenticated,
        "username": username,
        "role": role,
        "accessible": accessible,
        "jwt_error": getattr(request, "jwt_error", None),
    }
    return render(request, "core/check.html", context)


def unauthorized_page(request):
    return unauthorized_response(request)


def forbidden_page(request):
    return forbidden_response(request)
