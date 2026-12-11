import json
import logging
import time
from uuid import uuid4
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken


logger = logging.getLogger("gateway.audit")


class AuditLoggingMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        # Start of request --------------
        request.request_id = str(uuid4())
        request.audit_start_time = time.perf_counter()

        # sending the request to continue the workflow
        response = self.get_response(request)

        # End of request ----------------

        # Identify successful authentication requests and extract the user's ID
        # from the access token issued by SimpleJWT.
        if request.path == "/auth/token/":
            request.audit_service = "authentication"
            if response.status_code == 200:
                try:
                    access_token = response.data["access"]
                    token = AccessToken(access_token)
                    request.audit_user_id = token["user_id"]
                except Exception:
                    pass

        # Identify successful token refresh requests and extract the user's ID
        # from the validated refresh token sent by the client.
        elif request.path == "/auth/token/refresh/":
            request.audit_service = "refresh_token"
            if response.status_code == 200:
                try:
                    data = json.loads(request.body)
                    refresh_token = data.get("refresh")

                    token = RefreshToken(refresh_token)
                    request.audit_user_id = token["user_id"]
                except Exception:
                    pass

        # duration of handling request.
        duration = (
            time.perf_counter() - request.audit_start_time
        ) * 1000

        log_data = {
            "request_id": request.request_id,
            "user_id": getattr(request, "audit_user_id", None), # This and the down attribute are added to the request in GatewayAPIView
            "service": getattr(request, "audit_service", "unknown"),
            "method": request.method,
            "path": request.path,
            "status_code": response.status_code,
            "duration_ms": round(duration, 2),
        }

        logger.info(json.dumps(log_data))

        response["X-Request-Id"] = request.request_id

        return response