from __future__ import annotations

from typing import Any

import jwt
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render

from .auth import decode_token, get_token_from_header, jwt_required


def profile_api(request: HttpRequest) -> JsonResponse:
    return _profile_payload_response(request)


def admin_api(request: HttpRequest) -> JsonResponse:
    return _profile_payload_response(request, required_role='admin')


def _profile_payload_response(request: HttpRequest, required_role: str | None = None) -> JsonResponse:
    decorator = jwt_required(required_role=required_role)
    return decorator(lambda req: JsonResponse({
        'user': req.jwt_payload['sub'],
        'role': req.jwt_payload['role'],
        'message': 'Hello from resource server',
    }))(request)


def ui_check(request: HttpRequest) -> HttpResponse:
    token = get_token_from_header(request)
    payload: dict[str, Any] | None = None
    error: str | None = None
    if token:
        try:
            payload = decode_token(token)
        except jwt.ExpiredSignatureError:
            error = 'token 已过期'
        except jwt.InvalidTokenError:
            error = 'token 无效'
    else:
        error = '没有携带 Authorization: Bearer <token> 请求头'

    return render(request, 'ui_check.html', {'payload': payload, 'error': error, 'token': token})


def ui_401(request: HttpRequest) -> HttpResponse:
    return render(request, 'ui_401.html')


def ui_403(request: HttpRequest) -> HttpResponse:
    return render(request, 'ui_403.html')
