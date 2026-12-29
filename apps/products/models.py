from decimal import Decimal
from typing import Self, cast

from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField("nome", max_length=80, unique=True)

    class Meta:
        verbose_name = "categoria"
        verbose_name_plural = "categorias"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Brand(models.Model):
    name = models.CharField("nome", max_length=80, unique=True)
    image = models.ImageField("imagem", upload_to="brands/", blank=True)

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
    # PROTECT: uma categoria com produtos não pode ser apagada sem antes mover os produtos.
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="categoria",
    )
    # Opcional: nem todo produto tem marca, como uma esponja vendida a granel.
    brand = models.ForeignKey(
        Brand,
        on_delete=models.PROTECT,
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
