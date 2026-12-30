from decimal import Decimal

from django.contrib import admin, messages
from django.contrib.admin.actions import delete_selected
from django.contrib.admin.models import ADDITION, LogEntry
from django.contrib.admin.options import InlineModelAdmin
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Model, QuerySet
from django.db.models.fields.files import ImageFieldFile
from django.http import HttpRequest, HttpResponse
from django.template.response import TemplateResponse
from django.urls import reverse
from django.utils.formats import number_format
from django.utils.html import format_html
from django.utils.safestring import SafeString, mark_safe

from apps.panel.filters import MultipleRelatedFilter

from .models import Brand, Category, Product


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


class ReadOnlyProductInline(admin.TabularInline):
    """Produtos na página da categoria ou da marca, só para consulta.

    Para editar, a pessoa abre o produto pelo link do nome.
    """

    extra = 0
    can_delete = False
    verbose_name_plural = "produtos cadastrados aqui"

    def get_product(self, obj: Model) -> Product:
        """O produto da linha. Categorias passam pela tabela que liga as duas pontas."""
        return obj if isinstance(obj, Product) else getattr(obj, "product")  # noqa: B009

    def has_add_permission(self, request: HttpRequest, obj: Model | None = None) -> bool:
        return False

    def has_change_permission(self, request: HttpRequest, obj: Model | None = None) -> bool:
        return False

    @admin.display(description="imagem")
    def thumbnail(self, obj: Model) -> SafeString:
        return render_thumbnail(self.get_product(obj).image)

    @admin.display(description="nome")
    def name_link(self, obj: Model) -> SafeString:
        product = self.get_product(obj)
        url = reverse("admin:products_product_change", args=[product.pk])
        return format_html('<a href="{}">{}</a>', url, product.name)

    @admin.display(description="marca")
    def brand_name(self, obj: Model) -> str:
        return str(self.get_product(obj).brand or "-")

    @admin.display(description="categorias")
    def category_names(self, obj: Model) -> str:
        return self.get_product(obj).category_names() or "-"

    @admin.display(description="unidade")
    def unit(self, obj: Model) -> str:
        return self.get_product(obj).unit or "-"

    @admin.display(description="código (SKU)")
    def sku(self, obj: Model) -> str:
        return self.get_product(obj).sku

    @admin.display(description="preço")
    def formatted_price(self, obj: Model) -> str:
        return format_price(self.get_product(obj).price)

    @admin.display(description="ativo", boolean=True)
    def is_active(self, obj: Model) -> bool:
        return self.get_product(obj).active


class CategoryProductInline(ReadOnlyProductInline):
    model = Product.categories.through
    help_model = Product
    fields = ["thumbnail", "name_link", "brand_name", "unit", "sku", "formatted_price", "is_active"]
    readonly_fields = [
        "thumbnail",
        "name_link",
        "brand_name",
        "unit",
        "sku",
        "formatted_price",
        "is_active",
    ]

    def get_queryset(self, request: HttpRequest) -> QuerySet[Model]:
        queryset = super().get_queryset(request)
        return queryset.select_related("product__brand").order_by("product__name")


class BrandProductInline(ReadOnlyProductInline):
    model = Product
    fields = [
        "thumbnail",
        "name_link",
        "category_names",
        "unit",
        "sku",
        "formatted_price",
        "is_active",
    ]
    readonly_fields = [
        "thumbnail",
        "name_link",
        "category_names",
        "unit",
        "sku",
        "formatted_price",
        "is_active",
    ]

    def get_queryset(self, request: HttpRequest) -> QuerySet[Model]:
        return super().get_queryset(request).prefetch_related("categories")


class CreatedByAdmin(admin.ModelAdmin):
    """Mostra quem criou o item, a partir do histórico que o próprio painel grava."""

    @admin.display(description="criado por")
    def created_by(self, obj: Model) -> str:
        entry = (
            LogEntry.objects.filter(
                content_type=ContentType.objects.get_for_model(obj),
                object_id=str(obj.pk),
                action_flag=ADDITION,
            )
            .select_related("user")
            .order_by("action_time")
            .first()
        )
        # Sem registro: criado fora do painel, ou o usuário que criou foi apagado
        return str(entry.user) if entry else "Não registrado"


class ProductGroupAdmin(CreatedByAdmin):
    """Base de categoria e marca, que agrupam produtos.

    Ao apagar um grupo, a página pergunta o que fazer com os produtos dele. Cada classe diz quais
    são os produtos, como a escolha é lida e como a exclusão é feita.
    """

    actions = ["delete_selected"]
    delete_confirmation_template = "admin/products/delete_group.html"
    delete_selected_confirmation_template = "admin/products/delete_groups.html"
    products_template: str
    readonly_fields = ["created_by"]

    def get_fields(
        self, request: HttpRequest, obj: Model | None = None
    ) -> list[list[str] | tuple[str, ...] | tuple[()] | str]:
        fields = [*super().get_fields(request, obj)]
        return [*fields, "created_by"] if obj else fields

    def products_of(self, group_ids: list[int]) -> QuerySet[Product]:
        raise NotImplementedError

    def products_to_delete(self, request: HttpRequest, group_ids: list[int]) -> QuerySet[Product]:
        """Dos produtos dos grupos, os que a pessoa escolheu apagar."""
        raise NotImplementedError

    def delete_groups(self, group_ids: list[int], products: list[Product]) -> None:
        raise NotImplementedError

    def get_queryset(self, request: HttpRequest) -> QuerySet[Model]:
        return super().get_queryset(request).annotate(product_count=Count("products"))

    @admin.display(description="produtos", ordering="product_count")
    def product_count(self, obj: Model) -> int:
        return getattr(obj, "product_count", 0)

    def delete_view(
        self, request: HttpRequest, object_id: str, extra_context: dict[str, object] | None = None
    ) -> HttpResponse:
        context: dict[str, object] = {}
        if object_id.isdecimal():
            context = self._deletion_context(request, self.model.objects.filter(pk=object_id))
        return super().delete_view(request, object_id, {**context, **(extra_context or {})})

    @admin.action(
        permissions=["delete"], description="Remover %(verbose_name_plural)s selecionadas"
    )
    def delete_selected(
        self, request: HttpRequest, queryset: QuerySet[Model]
    ) -> HttpResponse | None:
        response = delete_selected(self, request, queryset)
        if isinstance(response, TemplateResponse):
            response.context_data = {
                **(response.context_data or {}),
                **self._deletion_context(request, queryset),
            }
        return response

    def delete_model(self, request: HttpRequest, obj: Model) -> None:
        self._delete(request, [obj.pk])

    def delete_queryset(self, request: HttpRequest, queryset: QuerySet[Model]) -> None:
        self._delete(request, list(queryset.values_list("pk", flat=True)))

    def _can_delete_products(self, request: HttpRequest) -> bool:
        return self.admin_site.get_model_admin(Product).has_delete_permission(request)

    def _deletion_context(self, request: HttpRequest, groups: QuerySet[Model]) -> dict[str, object]:
        products = self.products_of(list(groups.values_list("pk", flat=True)))
        return {
            "groups": groups,
            "products": products.select_related("brand").prefetch_related("categories"),
            "products_template": self.products_template,
            "can_delete_products": self._can_delete_products(request),
        }

    @transaction.atomic
    def _delete(self, request: HttpRequest, group_ids: list[int]) -> None:
        products = self.products_to_delete(request, group_ids)
        count = len(products)
        if count and not self._can_delete_products(request):
            raise PermissionDenied

        if count:
            self.admin_site.get_model_admin(Product).log_deletions(request, products)
        self.delete_groups(group_ids, list(products))
        if count:
            text = "1 produto apagado junto." if count == 1 else f"{count} produtos apagados junto."
            self.message_user(request, text, messages.SUCCESS)


@admin.register(Category)
class CategoryAdmin(ProductGroupAdmin):
    """Ao apagar uma categoria, a pessoa marca quais produtos dela quer apagar junto."""

    list_display = ["name", "product_count"]
    fields = ["name"]
    search_fields = ["name"]
    products_template = "admin/products/_choose_products.html"

    def get_inlines(
        self, request: HttpRequest, obj: Category | None
    ) -> list[type[InlineModelAdmin]]:
        return [CategoryProductInline] if obj else []

    def products_of(self, group_ids: list[int]) -> QuerySet[Product]:
        return Product.objects.filter(categories__in=group_ids).distinct()

    def products_to_delete(self, request: HttpRequest, group_ids: list[int]) -> QuerySet[Product]:
        chosen = [int(pk) for pk in request.POST.getlist("delete_products") if pk.isdecimal()]
        return self.products_of(group_ids).filter(pk__in=chosen)

    def delete_groups(self, group_ids: list[int], products: list[Product]) -> None:
        categories = Category.objects.filter(pk__in=group_ids)
        categories.delete_with_products([product.pk for product in products])


@admin.register(Brand)
class BrandAdmin(ProductGroupAdmin):
    """Ao apagar uma marca, a pessoa apaga todos os produtos dela ou os deixa sem marca."""

    list_display = ["thumbnail", "name", "product_count"]
    list_display_links = ["name"]
    search_fields = ["name"]
    readonly_fields = ["image_preview", "created_by"]
    fields = ["name", "image", "image_preview"]
    products_template = "admin/products/_keep_or_delete_products.html"

    def get_inlines(self, request: HttpRequest, obj: Brand | None) -> list[type[InlineModelAdmin]]:
        return [BrandProductInline] if obj else []

    def products_of(self, group_ids: list[int]) -> QuerySet[Product]:
        return Product.objects.filter(brand__in=group_ids)

    def products_to_delete(self, request: HttpRequest, group_ids: list[int]) -> QuerySet[Product]:
        # Sem uma escolha clara de apagar, os produtos ficam
        if request.POST.get("products_action") != "delete":
            return Product.objects.none()
        return self.products_of(group_ids)

    def delete_groups(self, group_ids: list[int], products: list[Product]) -> None:
        brands = Brand.objects.filter(pk__in=group_ids)
        if products:
            brands.delete_with_products()
        else:
            brands.delete()

    @admin.display(description="imagem")
    def thumbnail(self, obj: Brand) -> SafeString:
        return render_thumbnail(obj.image)

    @admin.display(description="imagem atual")
    def image_preview(self, obj: Brand) -> SafeString:
        return render_thumbnail(obj.image)


@admin.register(Product)
class ProductAdmin(CreatedByAdmin):
    list_display = [
        "thumbnail",
        "name",
        "brand",
        "unit",
        "category_names",
        "sku",
        "formatted_price",
        "active",
    ]
    list_display_links = ["name"]
    list_editable = ["active"]
    list_filter = [
        "active",
        ("categories", MultipleRelatedFilter),
        ("brand", MultipleRelatedFilter),
    ]
    list_select_related = ["brand"]
    search_fields = ["name", "brand__name", "sku"]
    autocomplete_fields = ["categories", "brand"]
    readonly_fields = ["image_preview", "created_by", "created_at", "updated_at"]
    fieldsets = [
        (
            "Produto",
            {
                "fields": [
                    "name",
                    "brand",
                    "unit",
                    "categories",
                    "description",
                    "image",
                    "image_preview",
                ]
            },
        ),
        ("Venda", {"fields": ["sku", "price", "active"]}),
        (
            "Registro",
            {"fields": ["created_by", "created_at", "updated_at"], "classes": ["collapse"]},
        ),
    ]

    def get_queryset(self, request: HttpRequest) -> QuerySet[Product]:
        return super().get_queryset(request).prefetch_related("categories")

    @admin.display(description="categorias", empty_value="-")
    def category_names(self, obj: Product) -> str:
        return obj.category_names()

    @admin.display(description="imagem")
    def thumbnail(self, obj: Product) -> SafeString:
        return render_thumbnail(obj.image)

    @admin.display(description="imagem atual")
    def image_preview(self, obj: Product) -> SafeString:
        return render_thumbnail(obj.image)

    @admin.display(description="preço", ordering="price")
    def formatted_price(self, obj: Product) -> str:
        return format_price(obj.price)
