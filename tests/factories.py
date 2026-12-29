from decimal import Decimal

import factory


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

    category = factory.SubFactory(CategoryFactory)
    name = factory.Sequence(lambda n: f"Produto {n}")
    unit = "500 ml"
    sku = factory.Sequence(lambda n: f"SKU-{n:05d}")
    price = Decimal("9.90")
