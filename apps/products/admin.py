from django.contrib import admin
from django.db.models import Count, QuerySet
from django.db.models.fields.files import ImageFieldFile
from django.http import HttpRequest
from django.utils.formats import number_format
from django.utils.html import format_html
from django.utils.safestring import SafeString, mark_safe

from .models import Brand, Category, Product


def render_thumbnail(image: ImageFieldFile) -> SafeString:
    """Miniatura da imagem, ou um ícone no lugar quando ela não foi enviada."""
    if not image:
        return mark_safe(
            '<span class="admin-thumb admin-thumb-empty" title="Sem imagem">'
            '<i class="far fa-image" aria-hidden="true"></i></span>'
        )
    return format_html('<img src="{}" alt="" class="admin-thumb" loading="lazy">', image.url)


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
    list_display = ["thumbnail", "name", "product_count"]
    list_display_links = ["name"]
    search_fields = ["name"]
    readonly_fields = ["image_preview"]
    fields = ["name", "image", "image_preview"]

    def get_queryset(self, request: HttpRequest) -> QuerySet[Brand]:
        return super().get_queryset(request).annotate(product_count=Count("products"))

    @admin.display(description="imagem")
    def thumbnail(self, obj: Brand) -> SafeString:
        return render_thumbnail(obj.image)

    @admin.display(description="imagem atual")
    def image_preview(self, obj: Brand) -> SafeString:
        return render_thumbnail(obj.image)

    @admin.display(description="produtos", ordering="product_count")
    def product_count(self, obj: Brand) -> int:
        return getattr(obj, "product_count", 0)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        "thumbnail",
        "name",
        "brand",
        "unit",
        "category",
        "sku",
        "formatted_price",
        "active",
    ]
    list_display_links = ["name"]
    list_editable = ["active"]
    list_filter = ["active", "category", "brand"]
    list_select_related = ["category", "brand"]
    search_fields = ["name", "brand__name", "sku"]
    autocomplete_fields = ["category", "brand"]
    readonly_fields = ["image_preview", "created_at", "updated_at"]
    fieldsets = [
        (
            "Produto",
            {
                "fields": [
                    "name",
                    "brand",
                    "unit",
                    "category",
                    "description",
                    "image",
                    "image_preview",
                ]
            },
        ),
        ("Venda", {"fields": ["sku", "price", "active"]}),
        ("Registro", {"fields": ["created_at", "updated_at"], "classes": ["collapse"]}),
    ]

    @admin.display(description="imagem")
    def thumbnail(self, obj: Product) -> SafeString:
        return render_thumbnail(obj.image)

    @admin.display(description="imagem atual")
    def image_preview(self, obj: Product) -> SafeString:
        return render_thumbnail(obj.image)

    @admin.display(description="preço", ordering="price")
    def formatted_price(self, obj: Product) -> str:
        return f"R$ {number_format(obj.price, decimal_pos=2, force_grouping=True)}"
