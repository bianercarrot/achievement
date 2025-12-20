from __future__ import annotations

from functools import wraps
from typing import Any, Callable

import jwt
from django.conf import settings
from django.http import HttpRequest, HttpResponse, JsonResponse


def get_token_from_header(request: HttpRequest) -> str | None:
    auth = request.META.get('HTTP_AUTHORIZATION', '')
    if auth.startswith('Bearer '):
        return auth.split(' ', 1)[1]
    return None


def decode_token(token: str) -> dict[str, Any]:
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])


def jwt_required(required_role: str | None = None) -> Callable[[Callable[..., HttpResponse]], Callable[..., HttpResponse]]:
    def decorator(view_func: Callable[..., HttpResponse]) -> Callable[..., HttpResponse]:
        @wraps(view_func)
        def _wrapped(request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
            token = get_token_from_header(request)
            if not token:
                return JsonResponse({'detail': '缺少 Authorization: Bearer <token> 请求头'}, status=401)
            try:
                payload = decode_token(token)
            except jwt.ExpiredSignatureError:
                return JsonResponse({'detail': 'token 已过期'}, status=401)
            except jwt.InvalidTokenError:
                return JsonResponse({'detail': 'token 无效'}, status=401)

            if required_role and payload.get('role') != required_role:
                return JsonResponse({'detail': '权限不足，需要角色: ' + required_role}, status=403)

            request.jwt_payload = payload  # type: ignore[attr-defined]
            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator
