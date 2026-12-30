from collections.abc import Iterable
from decimal import Decimal
from typing import Self, cast

from django.core.validators import MinValueValidator
from django.db import models, transaction


class CategoryQuerySet(models.QuerySet["Category"]):
    @transaction.atomic
    def delete_with_products(self, product_ids: Iterable[int]) -> None:
        """Apaga as categorias e, dos produtos delas, só os escolhidos.

        Um produto escolhido é apagado mesmo que também esteja em outra categoria. Os demais
        continuam no banco e apenas saem das categorias apagadas.
        """
        chosen = Product.objects.filter(categories__in=self, pk__in=product_ids)
        # Lista de ids porque o banco não apaga a partir de uma consulta com distinct()
        Product.objects.filter(pk__in=list(chosen.values_list("pk", flat=True))).delete()
        self.delete()


class Category(models.Model):
    name = models.CharField("nome", max_length=80, unique=True)

    objects = cast("CategoryQuerySet", CategoryQuerySet.as_manager())

    class Meta:
        verbose_name = "categoria"
        verbose_name_plural = "categorias"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class BrandQuerySet(models.QuerySet["Brand"]):
    @transaction.atomic
    def delete_with_products(self) -> None:
        """Apaga as marcas e todos os produtos delas."""
        Product.objects.filter(brand__in=self).delete()
        self.delete()


class Brand(models.Model):
    name = models.CharField("nome", max_length=80, unique=True)
    image = models.ImageField("imagem", upload_to="brands/", blank=True)

    objects = cast("BrandQuerySet", BrandQuerySet.as_manager())

    class Meta:
        verbose_name = "marca"
        verbose_name_plural = "marcas"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class ProductQuerySet(models.QuerySet["Product"]):
    def active(self) -> Self:
        """Produtos que aparecem no catálogo."""
        return self.filter(active=True)


class Product(models.Model):
    # Um produto pode estar em várias categorias ou em nenhuma. Apagar a categoria não apaga o
    # produto; para apagar os dois, use Category.objects.delete_with_products().
    categories = models.ManyToManyField(
        Category,
        blank=True,
        related_name="products",
        verbose_name="categorias",
    )
    # Uma marca tem vários produtos; cada produto tem no máximo uma marca.
    # Opcional: nem todo produto tem marca, como uma esponja vendida a granel.
    # Apagar a marca deixa os produtos sem marca; para apagar os dois, use
    # Brand.objects.delete_with_products().
    brand = models.ForeignKey(
        Brand,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
        verbose_name="marca",
    )
    name = models.CharField("nome", max_length=120)
    description = models.TextField("descrição", blank=True, default="")
    unit = models.CharField(
        "unidade",
        max_length=40,
        blank=True,
        default="",
        help_text="Ex.: 5 L, 500 ml, pacote com 3.",
    )
    sku = models.CharField("código (SKU)", max_length=40, unique=True)
    price = models.DecimalField(
        "preço",
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    image = models.ImageField("imagem", upload_to="products/", blank=True)
    # Pedidos antigos apontam para o produto: em vez de apagar, desmarque para tirar do catálogo.
    active = models.BooleanField(
        "ativo",
        default=True,
        help_text="Desmarque para tirar do catálogo sem apagar o produto.",
    )
    created_at = models.DateTimeField("criado em", auto_now_add=True)
    updated_at = models.DateTimeField("atualizado em", auto_now=True)

    objects = cast("ProductQuerySet", ProductQuerySet.as_manager())

    class Meta:
        verbose_name = "produto"
        verbose_name_plural = "produtos"
        ordering = ["name"]
        indexes = [models.Index(fields=["active", "name"])]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gt=0),
                name="product_price_positive",
                violation_error_message="O preço precisa ser maior que zero.",
            ),
        ]

    def __str__(self) -> str:
        if not self.unit:
            return self.name
        return f"{self.name} ({self.unit})"

    def category_names(self) -> str:
        """Nomes das categorias, separados por vírgula. Em listas, use prefetch_related()."""
        return ", ".join(category.name for category in self.categories.all())
