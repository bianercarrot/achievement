from __future__ import annotations

import json
from typing import Any

import jwt
import requests
from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render


def _decode_token(token: str) -> dict[str, Any]:
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])


def index(request: HttpRequest) -> HttpResponse:
    token = request.session.get('token')
    payload: dict[str, Any] | None = None
    error: str | None = None
    if token:
        try:
            payload = _decode_token(token)
        except jwt.ExpiredSignatureError:
            error = 'Token 已过期，请重新登录'
        except jwt.InvalidTokenError:
            error = 'Token 无效，请重新登录'
    context = {
        'token': token,
        'payload': payload,
        'error': error,
        'idp_login_url': f"{settings.IDP_LOGIN_URL}?next={settings.CLIENT_CALLBACK_URL}",
    }
    return render(request, 'index.html', context)


def start_login(request: HttpRequest) -> HttpResponse:
    return redirect(f"{settings.IDP_LOGIN_URL}?next={settings.CLIENT_CALLBACK_URL}")


def login_callback(request: HttpRequest) -> HttpResponse:
    token = request.GET.get('token')
    error = None
    if not token:
        error = '缺少 token 参数，无法完成登录'
    else:
        try:
            _decode_token(token)
            request.session['token'] = token
        except jwt.InvalidTokenError:
            error = '收到的 token 无效或已过期'
    return redirect('/') if error is None else render(request, 'index.html', {'error': error})


def logout_view(request: HttpRequest) -> HttpResponse:
    request.session.flush()
    return redirect('/')


def _call_resource(request: HttpRequest, path: str, expect_json: bool = True) -> HttpResponse:
    token = request.session.get('token')
    if not token:
        return render(request, 'resource_result.html', {
            'resource_path': path,
            'error': '请先在客户端完成登录再访问资源服务器。',
        })

    try:
        response = requests.get(
            f"{settings.RESOURCE_BASE_URL}{path}",
            headers={'Authorization': f'Bearer {token}'},
            timeout=5,
        )
    except requests.RequestException as exc:  # pragma: no cover - demo convenience
        return render(request, 'resource_result.html', {
            'resource_path': path,
            'error': f'访问资源服务器失败: {exc}',
        })

    body: Any
    if expect_json:
        try:
            body = response.json()
        except json.JSONDecodeError:
            body = response.text
    else:
        body = response.text

    return render(request, 'resource_result.html', {
        'resource_path': path,
        'status': response.status_code,
        'body': body,
        'token': token,
    })


def call_profile(request: HttpRequest) -> HttpResponse:
    return _call_resource(request, '/api/profile')


def call_admin(request: HttpRequest) -> HttpResponse:
    return _call_resource(request, '/api/admin')


def call_check(request: HttpRequest) -> HttpResponse:
    return _call_resource(request, '/ui/check', expect_json=False)
