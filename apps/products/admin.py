from django.contrib import admin
from django.db.models import Count, QuerySet
from django.http import HttpRequest
from django.utils.html import format_html

from .models import Brand, Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "product_count"]
    search_fields = ["name"]

    def get_queryset(self, request: HttpRequest) -> QuerySet[Category]:
        return super().get_queryset(request).annotate(product_count=Count("products"))

    @admin.display(description="produtos", ordering="product_count")
    def product_count(self, obj: Category) -> int:
        return getattr(obj, "product_count", 0)


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ["name", "image_preview", "product_count"]
    search_fields = ["name"]
    readonly_fields = ["image_preview"]
    fields = ["name", "image", "image_preview"]

    def get_queryset(self, request: HttpRequest) -> QuerySet[Brand]:
        return super().get_queryset(request).annotate(product_count=Count("products"))

    @admin.display(description="imagem")
    def image_preview(self, obj: Brand) -> str:
        if not obj.image:
            return "—"
        return format_html('<img src="{}" alt="" style="max-height: 48px;">', obj.image.url)

    @admin.display(description="produtos", ordering="product_count")
    def product_count(self, obj: Brand) -> int:
        return getattr(obj, "product_count", 0)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "brand", "unit", "category", "sku", "price", "active"]
    list_display_links = ["name"]
    list_editable = ["active"]
    list_filter = ["active", "category", "brand"]
    list_select_related = ["category", "brand"]
    search_fields = ["name", "brand__name", "sku"]
    autocomplete_fields = ["category", "brand"]
    readonly_fields = ["created_at", "updated_at"]
    fieldsets = [
        (None, {"fields": ["name", "brand", "unit", "category", "description", "image"]}),
        ("Venda", {"fields": ["sku", "price", "active"]}),
        ("Registro", {"fields": ["created_at", "updated_at"], "classes": ["collapse"]}),
    ]
