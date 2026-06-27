from django.contrib import admin
from django_tenants.admin import TenantAdminMixin

from .models import Ecole, Domain


@admin.register(Ecole)
class EcoleAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ("nom", "sigle", "ville", "schema_name", "active", "date_creation")
    search_fields = ("nom", "sigle", "ville")
    list_filter = ("active", "ville")


@admin.register(Domain)
class DomainAdmin(admin.ModelAdmin):
    list_display = ("domain", "tenant", "is_primary")
    search_fields = ("domain",)
