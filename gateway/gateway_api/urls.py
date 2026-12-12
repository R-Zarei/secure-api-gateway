from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (
    CatalogItemsProxyView,
    CatalogItemDetailProxyView,
    OperationsJobsProxyView,
    OperationsTestEchoProxyView,
    OperationsTestSlowProxyView
)


urlpatterns = [
    # Authentication
    path("auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # Gateway
    path('gateway/catalog/items/', CatalogItemsProxyView.as_view(), name="catalog_items"),
    path('gateway/catalog/items/<int:item_id>/', CatalogItemDetailProxyView.as_view(), name='catalog_item_detail'),
    path('gateway/ops/jobs/', OperationsJobsProxyView.as_view(), name="operations_jobs" ),
    # Test Endpoints
    path("gateway/ops/test/echo/",OperationsTestEchoProxyView.as_view(),),
    path("gateway/ops/test/slow/",OperationsTestSlowProxyView.as_view(),),
]
