from decimal import Decimal

import pytest
from django.apps import apps
from django.conf import settings
from django.contrib.admin.models import ADDITION, DELETION, LogEntry
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.urls import reverse

from apps.products.models import Brand, Category, Product
from tests.factories import BrandFactory, CategoryFactory, ProductFactory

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


def test_category_page_lists_only_its_own_products(admin_client):
    category = CategoryFactory()
    product = ProductFactory(
        name="Detergente neutro", price=Decimal("1234.50"), categories=[category, CategoryFactory()]
    )
    ProductFactory(name="Sabão em pó", categories=[CategoryFactory()])

    response = admin_client.get(reverse("admin:products_category_change", args=[category.pk]))

    content = response.content.decode()
    assert content.count(reverse("admin:products_product_change", args=[product.pk])) == 1
    assert "Detergente neutro" in content
    assert "R$ 1.234,50" in content
    assert "Sabão em pó" not in content


def test_brand_page_lists_only_its_own_products(admin_client):
    brand = BrandFactory()
    product = ProductFactory(name="Detergente neutro", brand=brand)
    ProductFactory(name="Sabão em pó", brand=BrandFactory())

    response = admin_client.get(reverse("admin:products_brand_change", args=[brand.pk]))

    content = response.content.decode()
    assert reverse("admin:products_product_change", args=[product.pk]) in content
    assert "Sabão em pó" not in content


def test_saving_category_keeps_its_products(admin_client):
    category = CategoryFactory()
    product = ProductFactory(categories=[category])

    response = admin_client.post(
        reverse("admin:products_category_change", args=[category.pk]),
        {
            "name": "Cozinha",
            "Product_categories-TOTAL_FORMS": "1",
            "Product_categories-INITIAL_FORMS": "1",
            "Product_categories-0-id": Product.categories.through.objects.get().pk,
            "Product_categories-0-DELETE": "on",
        },
    )

    assert response.status_code == 302
    assert product.category_names() == "Cozinha"


@pytest.mark.parametrize("model", ["category", "brand"])
def test_add_page_has_no_product_list(admin_client, model):
    response = admin_client.get(reverse(f"admin:products_{model}_add"))

    assert response.status_code == 200
    assert "inline-group" not in response.content.decode()


def test_category_page_has_no_n_plus_1(admin_client, django_assert_max_num_queries):
    category = CategoryFactory()
    for _ in range(12):
        ProductFactory(categories=[category], brand=BrandFactory())

    with django_assert_max_num_queries(10):
        admin_client.get(reverse("admin:products_category_change", args=[category.pk]))


def test_product_changelist_shows_all_categories(admin_client):
    ProductFactory(categories=[CategoryFactory(name="Cozinha"), CategoryFactory(name="Banheiro")])

    response = admin_client.get(reverse("admin:products_product_changelist"))

    assert "Banheiro, Cozinha" in response.content.decode()


def test_product_can_be_saved_without_category(admin_client):
    response = admin_client.post(
        reverse("admin:products_product_add"),
        {"name": "Vale-presente", "sku": "VALE-1", "price": "50.00", "active": "on"},
    )

    assert response.status_code == 302
    assert Product.objects.get(sku="VALE-1").categories.count() == 0


@pytest.fixture
def kitchen():
    return CategoryFactory(name="Cozinha")


@pytest.fixture
def kitchen_products(kitchen):
    shared = ProductFactory(name="Pano", categories=[kitchen, CategoryFactory(name="Banheiro")])
    return [ProductFactory(name="Detergente", categories=[kitchen]), shared]


def delete_category(client, category, product_ids):
    url = reverse("admin:products_category_delete", args=[category.pk])
    return client.post(url, {"post": "yes", "delete_products": product_ids})


def test_delete_page_lists_products_unchecked(admin_client, kitchen, kitchen_products):
    response = admin_client.get(reverse("admin:products_category_delete", args=[kitchen.pk]))

    content = response.content.decode()
    for product in kitchen_products:
        assert f'name="delete_products" value="{product.pk}"' in content
    assert "Banheiro, Cozinha" in content
    assert "checked" not in content


@pytest.mark.parametrize("chosen", [[], [0], [1], [0, 1]])
def test_deleting_category_deletes_only_checked_products(
    admin_client, kitchen, kitchen_products, chosen
):
    ids = [kitchen_products[i].pk for i in chosen]

    response = delete_category(admin_client, kitchen, ids)

    assert response.status_code == 302
    assert not Category.objects.filter(pk=kitchen.pk).exists()
    kept = {p.pk for i, p in enumerate(kitchen_products) if i not in chosen}
    assert set(Product.objects.values_list("pk", flat=True)) == kept


def test_deleted_products_are_logged(admin_client, kitchen, kitchen_products):
    delete_category(admin_client, kitchen, [kitchen_products[0].pk])

    names = LogEntry.objects.filter(action_flag=DELETION).values_list("object_repr", flat=True)
    assert set(names) == {"Cozinha", str(kitchen_products[0])}


def test_invalid_product_id_is_ignored(admin_client, kitchen, kitchen_products):
    response = delete_category(admin_client, kitchen, ["abc"])

    assert response.status_code == 302
    assert Product.objects.count() == 2


def test_bulk_delete_asks_and_deletes_only_checked_products(
    admin_client, kitchen, kitchen_products
):
    url = reverse("admin:products_category_changelist")
    data = {
        "action": "delete_selected",
        "_selected_action": list(Category.objects.values_list("pk", flat=True)),
    }

    page = admin_client.post(url, data).content.decode()
    assert page.count('name="delete_products"') == 2

    shared = kitchen_products[1]
    response = admin_client.post(url, {**data, "post": "yes", "delete_products": [shared.pk]})

    assert response.status_code == 302
    assert Category.objects.count() == 0
    assert list(Product.objects.all()) == [kitchen_products[0]]


def test_user_without_permission_cannot_delete_products(
    client, django_user_model, kitchen, kitchen_products
):
    user = django_user_model.objects.create_user("atendente", is_staff=True)
    user.user_permissions.set(
        Permission.objects.filter(codename__in=["view_category", "delete_category"])
    )
    client.force_login(user)

    page = client.get(reverse("admin:products_category_delete", args=[kitchen.pk]))
    assert 'name="delete_products"' not in page.content.decode()

    response = delete_category(client, kitchen, [kitchen_products[0].pk])

    assert response.status_code == 403
    assert Category.objects.filter(pk=kitchen.pk).exists()
    assert Product.objects.count() == 2


@pytest.fixture
def catalog():
    """Produtos por nome: o que cada um tem está no próprio nome."""
    kitchen, bathroom = CategoryFactory(name="Cozinha"), CategoryFactory(name="Banheiro")
    alfa, beta = BrandFactory(name="Alfa"), BrandFactory(name="Beta")
    ProductFactory(name="cozinha-alfa", categories=[kitchen], brand=alfa)
    ProductFactory(name="banheiro-beta", categories=[bathroom], brand=beta)
    ProductFactory(name="ambas-alfa", categories=[kitchen, bathroom], brand=alfa)
    ProductFactory(name="nenhuma-gama", brand=BrandFactory(name="Gama"))
    ProductFactory(name="lavanderia-sem-marca", categories=[CategoryFactory(name="Lavanderia")])


@pytest.mark.parametrize(
    ("categories", "brands", "expected"),
    [
        (["Cozinha"], [], {"cozinha-alfa", "ambas-alfa"}),
        (["Cozinha", "Banheiro"], [], {"cozinha-alfa", "banheiro-beta", "ambas-alfa"}),
        ([], ["Alfa", "Beta"], {"cozinha-alfa", "banheiro-beta", "ambas-alfa"}),
        (["Banheiro", "Lavanderia"], ["Alfa", "Gama"], {"ambas-alfa"}),
        (["Cozinha", None], [], {"cozinha-alfa", "ambas-alfa", "nenhuma-gama"}),
        ([], ["Beta", None], {"banheiro-beta", "lavanderia-sem-marca"}),
        ([None], [], {"nenhuma-gama"}),
    ],
)
def test_filters_accept_many_categories_and_brands(
    admin_client, catalog, categories, brands, expected
):
    params = {}
    for field, model, names in (("categories", Category, categories), ("brand", Brand, brands)):
        params[f"{field}__id__exact"] = [model.objects.get(name=n).pk for n in names if n]
        params[f"{field}__isnull"] = ["True"] if None in names else []

    response = admin_client.get(reverse("admin:products_product_changelist"), params)

    # Lista, e não conjunto: um produto em duas categorias marcadas não pode aparecer duas vezes
    names = [product.name for product in response.context["cl"].result_list]
    assert sorted(names) == sorted(expected)


def test_filter_keeps_chosen_options_checked(admin_client, catalog):
    chosen = Category.objects.filter(name__in=["Cozinha", "Banheiro"])
    params = {"categories__id__exact": [category.pk for category in chosen]}

    response = admin_client.get(reverse("admin:products_product_changelist"), params)

    content = response.content.decode()
    for category in Category.objects.all():
        option = f'name="categories__id__exact" value="{category.pk}"'
        assert (f"{option} checked" in content) is (category in chosen)
    assert "Sem categoria" in content
    assert "Sem marca" in content


def test_filter_with_invalid_value_does_not_break(admin_client, catalog):
    url = reverse("admin:products_product_changelist")

    response = admin_client.get(url, {"categories__id__exact": "abc"})

    assert response.status_code == 302


@pytest.fixture
def brand():
    brand = BrandFactory(name="Ypê")
    ProductFactory(name="Detergente", brand=brand)
    ProductFactory(name="Sabão", brand=brand)
    ProductFactory(name="Esponja")
    return brand


def delete_brand(client, brand, **data):
    url = reverse("admin:products_brand_delete", args=[brand.pk])
    return client.post(url, {"post": "yes", **data})


def test_brand_delete_page_keeps_products_by_default(admin_client, brand):
    response = admin_client.get(reverse("admin:products_brand_delete", args=[brand.pk]))

    content = response.content.decode()
    assert 'name="products_action" value="keep" checked' in content
    assert 'name="products_action" value="delete"' in content
    assert content.count("checked") == 1
    assert "Detergente" in content
    assert "Esponja" not in content


@pytest.mark.parametrize("data", [{}, {"products_action": "keep"}, {"products_action": "outro"}])
def test_deleting_brand_leaves_products_without_brand(admin_client, brand, data):
    response = delete_brand(admin_client, brand, **data)

    assert response.status_code == 302
    assert Brand.objects.count() == 0
    assert Product.objects.filter(brand=None).count() == 3


def test_deleting_brand_can_delete_all_its_products(admin_client, brand):
    response = delete_brand(admin_client, brand, products_action="delete")

    assert response.status_code == 302
    assert Brand.objects.count() == 0
    assert [product.name for product in Product.objects.all()] == ["Esponja"]
    assert LogEntry.objects.filter(action_flag=DELETION).count() == 3


@pytest.mark.parametrize(("action", "kept"), [("keep", 4), ("delete", 1)])
def test_bulk_delete_of_brands_asks_about_products(admin_client, brand, action, kept):
    ProductFactory(brand=BrandFactory())
    url = reverse("admin:products_brand_changelist")
    data = {
        "action": "delete_selected",
        "_selected_action": list(Brand.objects.values_list("pk", flat=True)),
    }

    page = admin_client.post(url, data).content.decode()
    assert 'name="products_action" value="keep" checked' in page

    response = admin_client.post(url, {**data, "post": "yes", "products_action": action})

    assert response.status_code == 302
    assert Brand.objects.count() == 0
    assert Product.objects.count() == kept


def test_user_without_permission_cannot_delete_brand_products(client, django_user_model, brand):
    user = django_user_model.objects.create_user("atendente", is_staff=True)
    user.user_permissions.set(
        Permission.objects.filter(codename__in=["view_brand", "delete_brand"])
    )
    client.force_login(user)

    page = client.get(reverse("admin:products_brand_delete", args=[brand.pk]))
    assert 'name="products_action"' not in page.content.decode()

    assert delete_brand(client, brand, products_action="delete").status_code == 403
    assert Brand.objects.filter(pk=brand.pk).exists()
    assert Product.objects.count() == 3


CREATION_DATA = [
    ("product", {"name": "Vale-presente", "sku": "VALE-1", "price": "50.00", "active": "on"}),
    ("category", {"name": "Cozinha"}),
    ("brand", {"name": "Ypê"}),
]


@pytest.mark.parametrize(("model", "data"), CREATION_DATA)
@pytest.mark.parametrize("popup", [{}, {"_popup": "1"}])
def test_creation_is_logged_with_the_user(client, django_user_model, model, data, popup):
    # O popup é o botão "+" ao lado de um campo, como o de marca no formulário do produto
    creator = django_user_model.objects.create_superuser("maria")
    client.force_login(creator)

    client.post(reverse(f"admin:products_{model}_add"), {**data, **popup})

    entry = LogEntry.objects.get(action_flag=ADDITION)
    assert entry.user == creator
    assert entry.content_type == ContentType.objects.get_by_natural_key("products", model)
    assert entry.object_id == str(apps.get_model("products", model).objects.get().pk)


@pytest.mark.parametrize(("model", "data"), CREATION_DATA)
def test_change_page_shows_who_created_it(client, admin_client, django_user_model, model, data):
    client.force_login(django_user_model.objects.create_superuser("maria"))
    client.post(reverse(f"admin:products_{model}_add"), data)
    pk = apps.get_model("products", model).objects.get().pk

    # Outra pessoa abre a página: vale quem criou, não quem está vendo
    response = admin_client.get(reverse(f"admin:products_{model}_change", args=[pk]))

    content = response.content.decode()
    assert "Criado por" in content
    assert "maria" in content


@pytest.mark.parametrize("factory", [ProductFactory, CategoryFactory, BrandFactory])
def test_change_page_says_when_creator_is_unknown(admin_client, factory):
    obj = factory()

    url = reverse(f"admin:products_{obj._meta.model_name}_change", args=[obj.pk])

    assert "Não registrado" in admin_client.get(url).content.decode()
