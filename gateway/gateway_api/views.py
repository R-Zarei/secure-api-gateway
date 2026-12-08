from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .permissions import IsCatalogUser, IsOperatorUser
import httpx
from django.conf import settings
from django.http import HttpResponse
from .proxy import forward_request


class CatalogItemsProxyView(APIView):
    permission_classes = [IsAuthenticated, IsCatalogUser]

    def get(self, request):

        # Read destination url from server-side settings
        target_url = f'{settings.CATALOG_SERVICE_URL}/items'

        try:
            upstream_response = httpx.get(
                url=target_url,
                params=request.query_params,
                headers={'Accept': request.headers.get('Accept', 'application/json')},
                timeout=settings.PROXY_TIMEOUT
            )

        except httpx.TimeoutException:
            return HttpResponse('Gateway Timeout', status=504)

        except httpx.RequestError:
            return HttpResponse('Backend Unavailable', status=502)

        # Return destination server's response to the client
        return HttpResponse(
            content=upstream_response.content,
            status=upstream_response.status_code,
            content_type=upstream_response.headers.get('Content-Type', 'application/json')
        )


class CatalogItemDetailProxyView(APIView):
    permission_classes = [IsAuthenticated, IsCatalogUser]

    def get(self, request, item_id):

        # Read destination url from server-side settings
        target_url = f'{settings.CATALOG_SERVICE_URL}/items/{item_id}'

        try:
            upstream_response = httpx.get(
                url=target_url,
                headers={'Accept': request.headers.get('Accept', 'application/json')},
                timeout=settings.PROXY_TIMEOUT
            )

        except httpx.TimeoutException:
            return HttpResponse('Gateway Timeout', status=504)

        except httpx.RequestError:
            return HttpResponse('Backend Unavailable', status=502)

        # Return destination server's response to the client
        return HttpResponse(
            content=upstream_response.content,
            status=upstream_response.status_code,
            content_type=upstream_response.headers.get('Content-Type', 'application/json')
        )


class OperationsJobsProxyView(APIView):
    permission_classes = [IsAuthenticated, IsOperatorUser]

    # Read destination url from server-side settings
    target_url = f'{settings.OPS_SERVICE_URL}/jobs'

    def get(self, request):
        try:
            upstream_response = httpx.get(
                url=self.target_url,
                headers={'Accept': request.headers.get('Accept', 'application/json')},
                timeout=settings.PROXY_TIMEOUT
            )

        except httpx.TimeoutException:
            return HttpResponse('Gateway Timeout', status=504)

        except httpx.RequestError:
            return HttpResponse('Backend Unavailable', status=502)

        # Return destination server's response to the client
        return HttpResponse(
            content=upstream_response.content,
            status=upstream_response.status_code,
            content_type=upstream_response.headers.get('Content-Type', 'application/json')
        )

    def post(self, request):
        try:
            upstream_response = httpx.post(
                url=self.target_url,
                content=request.body,
                headers={
                    'Content-Type': request.headers.get('Content-Type', 'application/json'),
                    'Accept': request.headers.get('Accept', 'application/json')
                },
                timeout=settings.PROXY_TIMEOUT
            )

        except httpx.TimeoutException:
            return HttpResponse('Gateway Timeout', status=504)

        except httpx.RequestError:
            return HttpResponse('Backend Unavailable', status=502)

        # Return destination server's response to the client
        return HttpResponse(
            content=upstream_response.content,
            status=upstream_response.status_code,
            content_type=upstream_response.headers.get('Content-Type', 'application/json')
        )


