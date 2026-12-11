import httpx
from django.conf import settings
from django.http import HttpResponse


MAX_BODY_SIZE = 1024 * 1024 # 1 MB


def forward_request(request, target_url):

    # Check request body size
    if len(request.body) > MAX_BODY_SIZE:
        return HttpResponse('Request payload too large', status=413)

    # request_id = str(uuid4())

    headers = {'X-Request-Id': request.request_id}  # request_id added to request in AuditLoggingMiddleware
    if 'Accept' in request.headers:
        headers['Accept'] = request.headers['Accept']

    if 'Content-Type' in request.headers:
        headers['Content-Type'] = request.headers['Content-Type']

    try:
        upstream_response = httpx.request(
            method=request.method,
            url=target_url,
            params=request.META.get('QUERY_STRING', ''),
            content=request.body or None,
            headers=headers,
            timeout=settings.PROXY_TIMEOUT,
        )

    except httpx.TimeoutException:
        return HttpResponse("Gateway Timeout", status=504)

    except httpx.RequestError:
        return HttpResponse("Backend Unavailable", status=502)

    # Return destination server's response to the client
    response = HttpResponse(
        content=upstream_response.content,
        status=upstream_response.status_code,
    )

    allowed_response_headers = [
        "Content-Type",
        "Cache-Control",
        "ETag",
    ]

    for header in allowed_response_headers:
        if header in upstream_response.headers:
            response[header] = upstream_response.headers[header]

    # response["X-Request-Id"] = request_id

    return response