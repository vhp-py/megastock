"""Permission mixins for class based views.

Anonymous users are redirected to the login page; authenticated users
without the required role get HTTP 403 (native AccessMixin behaviour).
"""
from django.contrib.auth.mixins import UserPassesTestMixin

from accounts.roles import can_create_requisition, is_warehouse


class WarehouseRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return is_warehouse(self.request.user)


class RequisitionCreatorRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return can_create_requisition(self.request.user)
