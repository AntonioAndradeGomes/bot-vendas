from decimal import Decimal
from typing import TYPE_CHECKING, cast

import factory

if TYPE_CHECKING:
    from apps.products.models import Product


class CategoryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "products.Category"

    name = factory.Sequence(lambda n: f"Categoria {n}")


class BrandFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "products.Brand"

    name = factory.Sequence(lambda n: f"Marca {n}")


class ProductFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "products.Product"
        skip_postgeneration_save = True

    name = factory.Sequence(lambda n: f"Produto {n}")
    unit = "500 ml"
    sku = factory.Sequence(lambda n: f"SKU-{n:05d}")
    price = Decimal("9.90")

    @factory.post_generation
    def categories(self, create, extracted, **kwargs):
        # Uso: ProductFactory(categories=[categoria])
        if create and extracted:
            cast("Product", self).categories.set(extracted)
