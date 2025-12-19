import jwt
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin


class JWTAuthenticationMiddleware(MiddlewareMixin):
    """Attach decoded JWT payload to the request if present and valid."""

    def process_request(self, request):
        request.jwt_payload = None
        request.jwt_error = None
        token = self._extract_token(request)
        if not token:
            return None

        try:
            payload = jwt.decode(
                token,
                settings.SSO_JWT_SECRET,
                algorithms=["HS256"],
                options={"verify_exp": True},
            )
            request.jwt_payload = payload
        except jwt.ExpiredSignatureError:
            request.jwt_error = "Token expired"
        except jwt.InvalidTokenError as exc:  # pylint: disable=broad-except
            request.jwt_error = str(exc)
        return None

    def _extract_token(self, request):
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if not auth_header or not auth_header.lower().startswith("bearer "):
            return None
        return auth_header.split(" ", 1)[1].strip() or None
