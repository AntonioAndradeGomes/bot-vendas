import pytest
from django.contrib.admin.models import ADDITION, CHANGE, DELETION, LogEntry
from django.contrib.auth.models import Permission
from django.urls import reverse

from apps.products.models import Product
from tests.factories import BrandFactory, CategoryFactory, ProductFactory

pytestmark = pytest.mark.django_db

URL = "/admin/admin/logentry/"


@pytest.fixture
def maria(django_user_model):
    return django_user_model.objects.create_superuser("maria")


def log(user, obj, flag, message=""):
    LogEntry.objects.log_actions(user.pk, [obj], flag, message)


def listed(response):
    return [
        (entry.user.username, entry.object_repr) for entry in response.context["cl"].result_list
    ]


def test_history_shows_who_did_what_and_when(client, maria):
    client.force_login(maria)
    data = {"name": "Vale-presente", "sku": "VALE-1", "price": "50.00", "active": "on"}
    client.post(reverse("admin:products_product_add"), data)
    pk = Product.objects.get().pk
    client.post(reverse("admin:products_product_change", args=[pk]), {**data, "price": "60.00"})
    client.post(reverse("admin:products_product_delete", args=[pk]), {"post": "yes"})

    response = client.get(URL)

    content = response.content.decode()
    assert [entry.action_flag for entry in response.context["cl"].result_list] == [
        DELETION,
        CHANGE,
        ADDITION,
    ]
    for text in ("maria", "Vale-presente", "Criou", "Alterou", "Apagou", "Preço", "Produto"):
        assert text in content


def test_history_is_in_the_menu(admin_client):
    content = admin_client.get(reverse("admin:index")).content.decode()

    assert URL in content
    assert "Histórico" in content
    assert "Flag de ação" not in admin_client.get(URL).content.decode()


def test_history_cannot_be_changed(admin_client, admin_user):
    log(admin_user, BrandFactory(), ADDITION)
    entry = LogEntry.objects.get()

    assert admin_client.get(f"{URL}add/").status_code == 403
    assert admin_client.post(f"{URL}{entry.pk}/change/", {}).status_code == 403
    assert admin_client.post(f"{URL}{entry.pk}/delete/", {"post": "yes"}).status_code == 403
    assert LogEntry.objects.filter(pk=entry.pk).exists()


def test_history_needs_permission(client, django_user_model):
    user = django_user_model.objects.create_user("atendente", is_staff=True)
    client.force_login(user)
    assert client.get(URL).status_code == 403

    user.user_permissions.add(Permission.objects.get(codename="view_logentry"))

    assert client.get(URL).status_code == 200


def test_filters_by_action_user_and_kind(admin_client, admin_user, maria):
    log(admin_user, ProductFactory(name="Pano", unit=""), ADDITION)
    log(maria, ProductFactory(name="Balde", unit=""), CHANGE)
    log(maria, CategoryFactory(name="Cozinha"), ADDITION)

    def names(**params):
        return {name for _, name in listed(admin_client.get(URL, params))}

    assert names(operation=ADDITION) == {"Pano", "Cozinha"}
    assert names(operation=[ADDITION, CHANGE]) == {"Pano", "Balde", "Cozinha"}
    assert names(operation=[CHANGE, DELETION]) == {"Balde"}
    assert names(operation="invalido") == set()
    assert names(user__id__exact=maria.pk) == {"Balde", "Cozinha"}
    assert names(kind="products.product") == {"Pano", "Balde"}
    assert names(kind=["products.product", "products.category"]) == {"Pano", "Balde", "Cozinha"}
    assert names(kind=["products.category", "auth.user"]) == {"Cozinha"}
    assert names(user__id__exact=[maria.pk, admin_user.pk]) == {"Pano", "Balde", "Cozinha"}
    assert names(kind="products.product", user__id__exact=maria.pk) == {"Balde"}
    assert names(kind="invalido") == set()


def test_search_by_item_and_user(admin_client, admin_user, maria):
    log(admin_user, BrandFactory(name="Alfa"), ADDITION)
    log(maria, BrandFactory(name="Beta"), ADDITION)

    assert listed(admin_client.get(URL, {"q": "Alfa"})) == [(admin_user.username, "Alfa")]
    assert listed(admin_client.get(URL, {"q": "maria"})) == [("maria", "Beta")]


def test_only_existing_items_have_a_link(admin_client, admin_user):
    kept, deleted = BrandFactory(name="Alfa"), BrandFactory(name="Beta")
    for brand in (kept, deleted):
        log(admin_user, brand, ADDITION)
    log(admin_user, deleted, DELETION)
    kept_url = reverse("admin:products_brand_change", args=[kept.pk])
    deleted_url = reverse("admin:products_brand_change", args=[deleted.pk])

    content = admin_client.get(URL).content.decode()

    assert kept_url in content
    assert deleted_url not in content


def test_history_has_no_n_plus_1(admin_client, django_user_model, django_assert_max_num_queries):
    for i in range(12):
        log(django_user_model.objects.create_user(f"pessoa{i}"), BrandFactory(), ADDITION)

    with django_assert_max_num_queries(14):
        admin_client.get(URL)


def test_user_with_history_cannot_be_deleted_in_the_admin(admin_client, maria):
    log(maria, BrandFactory(), ADDITION)

    response = admin_client.post(
        reverse("admin:auth_user_delete", args=[maria.pk]), {"post": "yes"}
    )

    assert response.status_code == 403
    assert LogEntry.objects.filter(user=maria).exists()


def test_history_includes_users_and_groups(admin_client, django_user_model):
    password = "senha-de-teste-123"
    admin_client.post(
        reverse("admin:auth_user_add"),
        {
            "username": "joana",
            "usable_password": "true",
            "password1": password,
            "password2": password,
        },
    )
    admin_client.post(reverse("admin:auth_group_add"), {"name": "Atendentes"})
    joana = django_user_model.objects.get(username="joana")
    admin_client.post(reverse("admin:auth_user_delete", args=[joana.pk]), {"post": "yes"})

    response = admin_client.get(URL)

    entries = [(e.object_repr, e.action_flag) for e in response.context["cl"].result_list]
    assert entries == [("joana", DELETION), ("Atendentes", ADDITION), ("joana", ADDITION)]
    content = response.content.decode()
    assert "Usuário" in content
    assert "Grupo" in content
    assert password not in content


@pytest.mark.parametrize("kind", ["auth.user", "auth.group"])
def test_kind_filter_offers_users_and_groups_before_any_record(admin_client, kind):
    content = admin_client.get(URL).content.decode()

    assert f'value="{kind}"' in content
