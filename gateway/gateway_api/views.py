from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .permissions import IsCatalogUser, IsOperatorUser
from django.conf import settings
from .proxy import forward_request
from .throttles import UserServiceRateThrottle


class CatalogItemsProxyView(APIView):
    permission_classes = [IsAuthenticated, IsCatalogUser]

    throttle_classes = [UserServiceRateThrottle]
    rate_limit_service = "catalog"

    def get(self, request):

        # Read destination url from server-side settings
        target_url = f'{settings.CATALOG_SERVICE_URL}/items'
        return forward_request(request, target_url)


class CatalogItemDetailProxyView(APIView):
    permission_classes = [IsAuthenticated, IsCatalogUser]

    throttle_classes = [UserServiceRateThrottle]
    rate_limit_service = "catalog"

    def get(self, request, item_id):

        # Read destination url from server-side settings
        target_url = f'{settings.CATALOG_SERVICE_URL}/items/{item_id}'
        return forward_request(request, target_url)


class OperationsJobsProxyView(APIView):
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


