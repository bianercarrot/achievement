from datetime import datetime, timezone
from typing import Any

import jwt
from django.conf import settings
from django.shortcuts import redirect, render
from django.http import HttpRequest, HttpResponse


def _generate_token(username: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        'sub': username,
        'role': role,
        'iat': now,
        'exp': now + settings.JWT_EXPIRES,
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def login_view(request: HttpRequest) -> HttpResponse:
    """展示登录页并在成功后颁发 JWT。"""

    next_url = request.GET.get('next') or request.POST.get('next')
    context: dict[str, Any] = {
        'next': next_url,
        'idp_name': settings.IDP_NAME,
    }

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = settings.SIMPLE_USERS.get(username)
        if user and user['password'] == password:
            request.session['user'] = username
            request.session['role'] = user['role']
            token = _generate_token(username, user['role'])
            if next_url:
                return redirect(f"{next_url}?token={token}")
            context.update({
                'token': token,
                'username': username,
                'role': user['role'],
                'exp_minutes': int(settings.JWT_EXPIRES.total_seconds() // 60),
            })
            return render(request, 'issue_token.html', context)
        context['error'] = '用户名或密码错误'
    elif request.session.get('user'):
        username = request.session.get('user')
        role = request.session.get('role') or 'user'
        token = _generate_token(username, role)
        if next_url:
            return redirect(f"{next_url}?token={token}")
        context.update({
            'token': token,
            'username': username,
            'role': role,
            'exp_minutes': int(settings.JWT_EXPIRES.total_seconds() // 60),
        })
        return render(request, 'issue_token.html', context)

    return render(request, 'login.html', context)


def token_issue_view(request: HttpRequest) -> HttpResponse:
    """在已经登录的情况下手动申请 token。"""
    username = request.session.get('user')
    role = request.session.get('role')
    if not username or not role:
        return redirect('/login/')

    token = _generate_token(username, role)
    next_url = request.GET.get('next')
    context = {
        'token': token,
        'username': username,
        'role': role,
        'next': next_url,
        'idp_name': settings.IDP_NAME,
        'exp_minutes': int(settings.JWT_EXPIRES.total_seconds() // 60),
    }
    if next_url:
        return redirect(f"{next_url}?token={token}")
    return render(request, 'issue_token.html', context)


def logout_view(request: HttpRequest) -> HttpResponse:
    request.session.flush()
    return redirect('/login/')
