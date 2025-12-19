from functools import wraps
from typing import Callable

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render


def unauthorized_response(request: HttpRequest) -> HttpResponse:
    return render(request, "core/401.html", status=401)


def forbidden_response(request: HttpRequest) -> HttpResponse:
    return render(request, "core/403.html", status=403)


def require_auth(view_func: Callable) -> Callable:
    @wraps(view_func)
    def _wrapped(request: HttpRequest, *args, **kwargs):
        if not getattr(request, "jwt_payload", None):
            return unauthorized_response(request)
        return view_func(request, *args, **kwargs)

    return _wrapped


def require_role(role: str) -> Callable:
    def decorator(view_func: Callable) -> Callable:
        @wraps(view_func)
        def _wrapped(request: HttpRequest, *args, **kwargs):
            payload = getattr(request, "jwt_payload", None)
            if not payload:
                return unauthorized_response(request)
            if payload.get("role") != role:
                return forbidden_response(request)
            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator
