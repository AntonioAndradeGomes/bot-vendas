from decimal import Decimal

from django.contrib import admin
from django.contrib.admin.options import InlineModelAdmin
from django.db.models import Count, Model, QuerySet
from django.db.models.fields.files import ImageFieldFile
from django.http import HttpRequest
from django.urls import reverse
from django.utils.formats import number_format
from django.utils.html import format_html
from django.utils.safestring import SafeString, mark_safe

from .models import Brand, Category, Product, ProductQuerySet


def render_thumbnail(image: ImageFieldFile) -> SafeString:
    """Miniatura da imagem, ou um ícone no lugar quando ela não foi enviada."""
    if not image:
        return mark_safe(
            '<span class="admin-thumb admin-thumb-empty" title="Sem imagem">'
            '<i class="far fa-image" aria-hidden="true"></i></span>'
        )
    return format_html('<img src="{}" alt="" class="admin-thumb" loading="lazy">', image.url)


def format_price(price: Decimal) -> str:
    return f"R$ {number_format(price, decimal_pos=2, force_grouping=True)}"


class ProductInline(admin.TabularInline):
    """Produtos na página da categoria ou da marca, só para consulta.

    Para editar, a pessoa abre o produto pelo link do nome.
    """

    model = Product
    extra = 0
    can_delete = False
    verbose_name_plural = "produtos cadastrados aqui"

    def get_queryset(self, request: HttpRequest) -> ProductQuerySet:
        return Product.objects.select_related("category", "brand")

    def has_add_permission(self, request: HttpRequest, obj: Model | None = None) -> bool:
        return False

    def has_change_permission(self, request: HttpRequest, obj: Model | None = None) -> bool:
        return False

    @admin.display(description="imagem")
    def thumbnail(self, obj: Product) -> SafeString:
        return render_thumbnail(obj.image)

    @admin.display(description="nome")
    def name_link(self, obj: Product) -> SafeString:
        url = reverse("admin:products_product_change", args=[obj.pk])
        return format_html('<a href="{}">{}</a>', url, obj.name)

    @admin.display(description="preço")
    def formatted_price(self, obj: Product) -> str:
        return format_price(obj.price)


class CategoryProductInline(ProductInline):
    fields = ["thumbnail", "name_link", "brand", "unit", "sku", "formatted_price", "active"]
    readonly_fields = [
        "thumbnail",
        "name_link",
        "brand",
        "unit",
        "sku",
        "formatted_price",
        "active",
    ]


class BrandProductInline(ProductInline):
    fields = ["thumbnail", "name_link", "category", "unit", "sku", "formatted_price", "active"]
    readonly_fields = [
        "thumbnail",
        "name_link",
        "category",
        "unit",
        "sku",
        "formatted_price",
        "active",
    ]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "product_count"]
    search_fields = ["name"]

    def get_queryset(self, request: HttpRequest) -> QuerySet[Category]:
        return super().get_queryset(request).annotate(product_count=Count("products"))

    def get_inlines(
        self, request: HttpRequest, obj: Category | None
    ) -> list[type[InlineModelAdmin]]:
        return [CategoryProductInline] if obj else []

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

    def get_inlines(self, request: HttpRequest, obj: Brand | None) -> list[type[InlineModelAdmin]]:
        return [BrandProductInline] if obj else []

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
        return format_price(obj.price)
