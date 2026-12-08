from rest_framework.permissions import BasePermission


class IsCatalogUser(BasePermission):
    """
    Jost Viewer and Operator users access to Catalog.
    """

    message = 'You dont have permission to access catalog'

    def has_permission(self, request, view):
        return request.user.groups.filter(name__in=['viewer', 'operator']).exists()


class IsOperatorUser(BasePermission):
    """
    Jost Operator users access to Operator.
    """

    message = 'You dont have permission to access operator'

    def has_permission(self, request, view):
        return request.user.groups.filter(name='operator').exists()
