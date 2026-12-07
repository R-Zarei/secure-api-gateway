from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import CatalogAccessView, OperatorAccessView


urlpatterns = [
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("gateway/catalog/test/", CatalogAccessView.as_view(), name="catalog_test"),
    path("gateway/operator/test/", OperatorAccessView.as_view(), name="operator_test"),
]
