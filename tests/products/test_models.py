from decimal import Decimal

import pytest
from django.db import IntegrityError

from apps.products.models import Brand, Category, Product
from tests.factories import BrandFactory, CategoryFactory, ProductFactory

pytestmark = pytest.mark.django_db


def test_new_product_starts_active():
    product = ProductFactory()

    assert product.active is True


def test_active_lists_only_products_in_the_catalog():
    in_catalog = ProductFactory(active=True)
    ProductFactory(active=False)

    assert list(Product.objects.active()) == [in_catalog]


def test_price_is_stored_as_decimal():
    product = ProductFactory(price=Decimal("12.50"))

    product.refresh_from_db()
    assert product.price == Decimal("12.50")


@pytest.mark.parametrize("price", [Decimal("0"), Decimal("-1.00")])
def test_price_must_be_positive(price):
    with pytest.raises(IntegrityError):
        ProductFactory(price=price)


def test_sku_is_unique():
    ProductFactory(sku="DET-500")

    with pytest.raises(IntegrityError):
        ProductFactory(sku="DET-500")


def test_category_name_is_unique():
    CategoryFactory(name="Cozinha")

    with pytest.raises(IntegrityError):
        CategoryFactory(name="Cozinha")


def test_category_is_optional():
    product = ProductFactory()

    product.full_clean()
    assert list(product.categories.all()) == []


def test_product_can_have_many_categories():
    kitchen, bathroom = CategoryFactory(name="Cozinha"), CategoryFactory(name="Banheiro")
    product = ProductFactory(categories=[kitchen, bathroom])

    assert list(product.categories.all()) == [bathroom, kitchen]
    assert product.category_names() == "Banheiro, Cozinha"


def test_deleting_category_keeps_its_products():
    category = CategoryFactory()
    product = ProductFactory(categories=[category])

    category.delete()

    assert list(product.categories.all()) == []
    assert Product.objects.filter(pk=product.pk).exists()


def test_delete_with_products_deletes_only_the_chosen_ones():
    kitchen, bathroom = CategoryFactory(), CategoryFactory()
    chosen = ProductFactory(categories=[kitchen, bathroom])
    kept = ProductFactory(categories=[kitchen])

    Category.objects.filter(pk=kitchen.pk).delete_with_products([chosen.pk])

    assert list(Category.objects.all()) == [bathroom]
    assert list(Product.objects.all()) == [kept]


def test_delete_with_products_ignores_products_from_other_categories():
    category = CategoryFactory()
    outsider = ProductFactory(categories=[CategoryFactory()])

    Category.objects.filter(pk=category.pk).delete_with_products([outsider.pk])

    assert Product.objects.filter(pk=outsider.pk).exists()


def test_product_without_image_is_valid():
    product = ProductFactory()

    product.full_clean()
    assert not product.image


@pytest.mark.parametrize(
    ("name", "unit", "expected"),
    [
        ("Detergente neutro", "500 ml", "Detergente neutro (500 ml)"),
        ("Esponja", "", "Esponja"),
    ],
)
def test_str_shows_name_and_unit(name, unit, expected):
    product = ProductFactory.build(name=name, unit=unit)

    assert str(product) == expected


def test_catalog_orders_products_by_name():
    # Sem acento na primeira letra: o SQLite ordena pelos bytes e põe "Á" depois do "S". A ordem
    # correta com acentos depende da collation do Postgres.
    ProductFactory(name="Sabão em pó")
    ProductFactory(name="Detergente neutro")

    assert [p.name for p in Product.objects.active()] == ["Detergente neutro", "Sabão em pó"]


def test_product_belongs_to_a_brand():
    brand = BrandFactory(name="Ypê")
    product = ProductFactory(brand=brand)

    product.refresh_from_db()
    assert product.brand == brand
    assert list(brand.products.all()) == [product]


def test_brand_is_optional():
    product = ProductFactory(brand=None)

    product.full_clean()
    assert product.brand is None


def test_brand_name_is_unique():
    BrandFactory(name="Ypê")

    with pytest.raises(IntegrityError):
        BrandFactory(name="Ypê")


def test_deleting_brand_leaves_its_products_without_brand():
    brand = BrandFactory()
    product = ProductFactory(brand=brand)

    brand.delete()

    product.refresh_from_db()
    assert product.brand is None


def test_brand_delete_with_products_deletes_all_of_its_products():
    brand, other = BrandFactory(), BrandFactory()
    ProductFactory.create_batch(2, brand=brand)
    kept = [ProductFactory(brand=other), ProductFactory(brand=None)]

    Brand.objects.filter(pk=brand.pk).delete_with_products()

    assert list(Brand.objects.all()) == [other]
    assert set(Product.objects.all()) == set(kept)


def test_brand_without_image_is_valid():
    brand = BrandFactory()

    brand.full_clean()
    assert not brand.image


def test_brand_str_is_its_name():
    assert str(BrandFactory.build(name="Ypê")) == "Ypê"
