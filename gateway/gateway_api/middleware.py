import json
import logging
import time
from uuid import uuid4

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