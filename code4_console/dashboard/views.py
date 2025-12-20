from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from typing import Any, Dict

import requests
from django.conf import settings
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt


@dataclass
class ServiceTarget:
    key: str
    name: str
    base_url: str
    check_path: str

    @property
    def check_url(self) -> str:
        return f"{self.base_url.rstrip('/')}{self.check_path}"

    def to_dict(self) -> Dict[str, str]:
        return {'key': self.key, 'name': self.name, 'base_url': self.base_url, 'check_url': self.check_url}


def _load_service_targets() -> list[ServiceTarget]:
    targets: list[ServiceTarget] = []
    for key, cfg in settings.SERVICE_ENDPOINTS.items():
        targets.append(ServiceTarget(
            key=key,
            name=cfg['name'],
            base_url=cfg['base_url'],
            check_path=cfg['check_path'],
        ))
    return targets


def dashboard(request: HttpRequest) -> HttpResponse:
    services = [target.to_dict() for target in _load_service_targets()]
    return render(request, 'dashboard/index.html', {
        'services': json.dumps(services),
        'default_port': settings.DEFAULT_CONSOLE_PORT,
    })


def _request_health(target: ServiceTarget) -> dict[str, Any]:
    try:
        response = requests.get(target.check_url, timeout=5)
        reachable = response.status_code < 500
        detail = f"HTTP {response.status_code}"
    except requests.RequestException as exc:  # pragma: no cover - network convenience
        reachable = False
        detail = str(exc)
    return {'key': target.key, 'name': target.name, 'status': 'up' if reachable else 'down', 'detail': detail}


def health_status(request: HttpRequest) -> JsonResponse:
    results = [_request_health(target) for target in _load_service_targets()]
    return JsonResponse({'services': results})


@csrf_exempt
def proxy_api(request: HttpRequest) -> JsonResponse:
    if request.method != 'POST':
        return JsonResponse({'error': '仅支持 POST'}, status=405)

    try:
        payload = json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'error': '请求体必须是 JSON'}, status=400)

    target_url = payload.get('url')
    method = payload.get('method', 'GET').upper()
    token = payload.get('token')
    body = payload.get('body')
    headers: dict[str, str] = {'User-Agent': 'code4-console'}

    if token:
        headers['Authorization'] = f'Bearer {token}'

    try:
        response = requests.request(method=method, url=target_url, headers=headers, json=body if isinstance(body, (dict, list)) else None, timeout=8)
    except requests.RequestException as exc:  # pragma: no cover - network convenience
        return JsonResponse({'error': f'请求失败: {exc}'}, status=502)

    content_type = response.headers.get('Content-Type', '')
    try:
        parsed_body: Any = response.json() if 'application/json' in content_type else response.text
    except json.JSONDecodeError:
        parsed_body = response.text

    return JsonResponse({
        'status': response.status_code,
        'headers': dict(response.headers),
        'body': parsed_body,
    })


def decode_jwt_parts(request: HttpRequest) -> JsonResponse:
    token = request.GET.get('token', '')
    if not token or token.count('.') != 2:
        return JsonResponse({'error': 'token 格式不正确'}, status=400)

    try:
        header_b64, payload_b64, _ = token.split('.')
        header_json = base64.urlsafe_b64decode(header_b64 + '===')
        payload_json = base64.urlsafe_b64decode(payload_b64 + '===')
        header = json.loads(header_json)
        payload = json.loads(payload_json)
    except (ValueError, json.JSONDecodeError):
        return JsonResponse({'error': '无法解析 JWT'}, status=400)

    return JsonResponse({'header': header, 'payload': payload})
