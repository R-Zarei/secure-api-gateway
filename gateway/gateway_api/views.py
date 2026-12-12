from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .permissions import IsCatalogUser, IsOperatorUser
from django.conf import settings
from .proxy import forward_request
from .throttles import UserServiceRateThrottle


# Overriding finalize_response method of APIView class
class GatewayAPIView(APIView):

    def finalize_response(self, request, response, *args, **kwargs):

        # extract Django-response from DRF-response
        django_request = request._request

        user = request.user

        if user and user.is_authenticated:
            django_request.audit_user_id = user.pk

        # get for service name form view classes.
        django_request.audit_service = getattr(
            self,
            "rate_limit_service",
            "unknown"
        )

        # After custom modifications, let the parent handle rendering and headers
        return super().finalize_response(
            request,
            response,
            *args,
            **kwargs
        )



class CatalogItemsProxyView(GatewayAPIView):
    permission_classes = [IsAuthenticated, IsCatalogUser]

    throttle_classes = [UserServiceRateThrottle]
    rate_limit_service = "catalog"

    def get(self, request):

        # Read destination url from server-side settings
        target_url = f'{settings.CATALOG_SERVICE_URL}/items'
        return forward_request(request, target_url)


class CatalogItemDetailProxyView(GatewayAPIView):
    permission_classes = [IsAuthenticated, IsCatalogUser]

    throttle_classes = [UserServiceRateThrottle]
    rate_limit_service = "catalog"

    def get(self, request, item_id):

        # Read destination url from server-side settings
        target_url = f'{settings.CATALOG_SERVICE_URL}/items/{item_id}'
        return forward_request(request, target_url)


class OperationsJobsProxyView(GatewayAPIView):
    permission_classes = [IsAuthenticated, IsOperatorUser]

    throttle_classes = [UserServiceRateThrottle]
    rate_limit_service = "operations"

    # Read destination url from server-side settings
    target_url = f'{settings.OPS_SERVICE_URL}/jobs'

    def get(self, request):
        return forward_request(request, self.target_url)

    def post(self, request):
        return forward_request(request, self.target_url)

    def put(self, request):
        return forward_request(request, self.target_url)

    def patch(self, request):
        return forward_request(request, self.target_url)

    def delete(self, request):
        return forward_request(request, self.target_url)


# views for request to test endpoint in operation servers for test 504 error and filter heders.
class OperationsTestEchoProxyView(GatewayAPIView):
    permission_classes = [IsAuthenticated, IsOperatorUser]
    throttle_classes = [UserServiceRateThrottle]
    rate_limit_service = "operations"

    def post(self, request):
        target_url = f'{settings.OPS_SERVICE_URL}/test/echo'
        return forward_request(request, target_url)


class OperationsTestSlowProxyView(GatewayAPIView):
    permission_classes = [IsAuthenticated, IsOperatorUser]
    throttle_classes = [UserServiceRateThrottle]
    rate_limit_service = "operations"

    def get(self, request):
        target_url = f'{settings.OPS_SERVICE_URL}/test/slow'
        return forward_request(request, target_url)