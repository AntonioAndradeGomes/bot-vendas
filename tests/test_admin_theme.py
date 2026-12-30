import pytest
from django.apps import apps
from django.conf import settings
from django.contrib import admin
from django.contrib.staticfiles import finders
from django.urls import reverse

from tests.factories import ProductFactory

pytestmark = pytest.mark.django_db


def test_every_model_in_the_admin_has_its_own_icon():
    icons = {key.lower() for key in settings.JAZZMIN_SETTINGS["icons"]}

    for model in admin.site._registry:
        assert model._meta.label_lower in icons
        assert model._meta.app_label in icons


def test_icons_point_to_existing_apps_and_models():
    for key in settings.JAZZMIN_SETTINGS["icons"]:
        if "." in key:
            apps.get_model(key)
        else:
            apps.get_app_config(key)


@pytest.mark.parametrize("key", ["site_logo", "site_icon", "custom_css", "custom_js"])
def test_theme_files_exist(key):
    assert finders.find(settings.JAZZMIN_SETTINGS[key])


def test_index_shows_product_count(admin_client):
    ProductFactory.create_batch(3)

    content = admin_client.get(reverse("admin:index")).content.decode()

    assert '<span class="info-box-number">3</span>' in content


def test_index_has_no_text_in_english(admin_client):
    content = admin_client.get(reverse("admin:index")).content.decode()

    assert "Dashboard" not in content
    assert "Copyright" not in content
    assert "Jazzmin version" not in content


def test_login_page_is_in_portuguese(client):
    content = client.get(reverse("admin:login")).content.decode()

    assert "Entre para continuar" in content
    assert "Welcome" not in content


def test_changelist_actions_are_in_portuguese(admin_client):
    ProductFactory()

    content = admin_client.get(reverse("admin:products_product_changelist")).content.decode()

    assert "Escolha uma opção" in content
    assert "Select an option" not in content


@pytest.mark.parametrize("changelist", ["products_product_changelist", "auth_user_changelist"])
def test_filters_have_no_count_button(admin_client, changelist):
    ProductFactory()

    content = admin_client.get(reverse(f"admin:{changelist}")).content.decode()

    assert "Mostrar contagem" not in content
    assert "_facets" not in content
