from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .permissions import IsCatalogUser, IsOperatorUser


class CatalogAccessView(APIView):
    permission_classes = [IsAuthenticated, IsCatalogUser]

    def get(self, request):
        return Response({
            "message": "You have access to catalog",
            "user": request.user.username,
            "service": "catalog",
        })


class OperatorAccessView(APIView):
    permission_classes = [IsAuthenticated, IsOperatorUser]

    def get(self, request):
        return Response({
            "message": "You have access to operator",
            "user": request.user.username,
            "service": "operator",
        })

