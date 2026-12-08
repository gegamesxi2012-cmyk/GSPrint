from django.contrib import admin
from .models import Order, Product


class SuperuserOnlyMixin:
    """Hide products/orders from any non-superuser staff account."""
    def has_module_permission(self, request): return request.user.is_superuser
    def has_view_permission(self, request, obj=None): return request.user.is_superuser
    def has_add_permission(self, request): return request.user.is_superuser
    def has_change_permission(self, request, obj=None): return request.user.is_superuser
    def has_delete_permission(self, request, obj=None): return request.user.is_superuser

@admin.register(Product)
class ProductAdmin(SuperuserOnlyMixin, admin.ModelAdmin):
    list_display = ("title", "category", "price", "is_active", "created_at")
    list_filter = ("category", "is_active")
    search_fields = ("title", "description")

@admin.register(Order)
class OrderAdmin(SuperuserOnlyMixin, admin.ModelAdmin):
    list_display = ("name", "phone", "product_title", "color", "is_completed", "created_at")
    list_filter = ("is_completed",)
