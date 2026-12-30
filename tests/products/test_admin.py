from decimal import Decimal

import pytest
from django.conf import settings
from django.urls import reverse

from tests.factories import BrandFactory, ProductFactory

pytestmark = pytest.mark.django_db


def test_settings_use_brazilian_portuguese_and_sao_paulo_time():
    assert settings.LANGUAGE_CODE == "pt-br"
    assert settings.TIME_ZONE == "America/Sao_Paulo"
    assert settings.USE_TZ is True


def test_admin_index_is_in_portuguese(admin_client):
    response = admin_client.get(reverse("admin:index"))

    assert response.status_code == 200
    content = response.content.decode()
    assert "Administração" in content
    assert "Produtos" in content
    assert "Categorias" in content
    assert "Marcas" in content


def test_product_changelist_shows_portuguese_labels(admin_client):
    ProductFactory(name="Detergente neutro")

    response = admin_client.get(reverse("admin:products_product_changelist"))

    assert response.status_code == 200
    content = response.content.decode()
    assert "Detergente neutro" in content
    assert "Preço" in content
    assert "Ativo" in content


def test_product_changelist_has_no_n_plus_1(admin_client, django_assert_max_num_queries):
    ProductFactory.create_batch(3, brand=BrandFactory())
    admin_client.get(reverse("admin:products_product_changelist"))

    for _ in range(10):
        ProductFactory(brand=BrandFactory())
    with django_assert_max_num_queries(12):
        response = admin_client.get(reverse("admin:products_product_changelist"))

    assert response.status_code == 200


def test_product_add_form_loads(admin_client):
    response = admin_client.get(reverse("admin:products_product_add"))

    assert response.status_code == 200
    assert "Código (SKU)" in response.content.decode()


def test_product_changelist_shows_brand_column(admin_client):
    ProductFactory(name="Detergente neutro", brand=BrandFactory(name="Ypê"))

    response = admin_client.get(reverse("admin:products_product_changelist"))

    content = response.content.decode()
    assert "Marca" in content
    assert "Ypê" in content


def test_product_changelist_searches_by_brand(admin_client):
    ProductFactory(name="Detergente neutro", brand=BrandFactory(name="Ypê"))
    ProductFactory(name="Sabão em pó", brand=BrandFactory(name="Omo"))

    response = admin_client.get(reverse("admin:products_product_changelist"), {"q": "Ypê"})

    content = response.content.decode()
    assert "Detergente neutro" in content
    assert "Sabão em pó" not in content


def test_brand_changelist_lists_brands_with_image_column(admin_client):
    brand = BrandFactory(name="Ypê")
    ProductFactory.create_batch(2, brand=brand)

    response = admin_client.get(reverse("admin:products_brand_changelist"))

    assert response.status_code == 200
    content = response.content.decode()
    assert "Ypê" in content
    assert "Imagem" in content


def test_brand_add_form_has_image_field(admin_client):
    response = admin_client.get(reverse("admin:products_brand_add"))

    assert response.status_code == 200
    assert 'type="file"' in response.content.decode()


def test_product_changelist_shows_price_in_reais(admin_client):
    ProductFactory(price=Decimal("1234.50"))

    response = admin_client.get(reverse("admin:products_product_changelist"))

    assert "R$ 1.234,50" in response.content.decode()


def test_product_changelist_shows_thumbnail_only_when_there_is_an_image(admin_client):
    ProductFactory(name="Com foto", image="products/foto.png")
    ProductFactory(name="Sem foto")

    response = admin_client.get(reverse("admin:products_product_changelist"))

    content = response.content.decode()
    assert content.count('class="admin-thumb"') == 1
    assert "/media/products/foto.png" in content
    assert content.count('class="admin-thumb admin-thumb-empty"') == 1
