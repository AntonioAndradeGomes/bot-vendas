import json
import re

import pytest
from django.contrib import admin
from django.contrib.admin.utils import flatten_fieldsets
from django.urls import reverse

from apps.panel.help import HELP_TEXTS, help_text
from apps.panel.templatetags.panel_help import filter_name
from tests.factories import BrandFactory, CategoryFactory, ProductFactory

pytestmark = pytest.mark.django_db

MODELS = list(admin.site._registry)


def page_help(response):
    """Os textos que a página entrega ao ajuda.js."""
    found = re.search(r'<script id="panel-help"[^>]*>(.*?)</script>', response.content.decode())
    assert found
    return json.loads(found[1])


@pytest.mark.parametrize("model", MODELS, ids=lambda model: model._meta.label)
def test_every_page_column_and_filter_has_help(rf, admin_user, model):
    model_admin = admin.site._registry[model]
    request = rf.get("/")
    request.user = admin_user
    changelist = model_admin.get_changelist_instance(request)
    columns = [name for name in changelist.list_display if name != "action_checkbox"]
    specs = changelist.get_filters(request)[0]

    missing = [name for name in ["", *columns] if not help_text(model, name)]
    missing += [
        f"filtro {filter_name(spec)}"
        for spec in specs
        if not help_text(model, filter_name(spec), is_filter=True)
    ]

    assert missing == []


@pytest.mark.parametrize("model", MODELS, ids=lambda model: model._meta.label)
def test_every_form_field_has_help(rf, admin_user, model):
    model_admin = admin.site._registry[model]
    request = rf.get("/")
    request.user = admin_user
    fields = set()
    for obj in (None, model(pk=1)):
        fields |= set(flatten_fieldsets(model_admin.get_fieldsets(request, obj)))

    assert [name for name in sorted(fields) if not help_text(model, name)] == []


def test_help_texts_point_to_registered_models():
    assert set(HELP_TEXTS) == {model._meta.label_lower for model in MODELS}


def test_changelist_delivers_help_for_columns_and_filters(admin_client):
    ProductFactory(categories=[CategoryFactory()], brand=BrandFactory())

    response = admin_client.get(reverse("admin:products_product_changelist"))

    data = page_help(response)
    assert data["page"].startswith("Tudo que a loja vende")
    assert data["columns"]["sku"] == "Código interno do produto. Não pode se repetir."
    # Um botão pronto por filtro: ativo, categorias e marca
    assert response.content.decode().count('class="help-icon"') == 3


def test_form_delivers_help_for_fields_and_model_help_text(admin_client):
    data = page_help(admin_client.get(reverse("admin:products_product_add")))

    assert "maior que zero" in data["fields"]["price"]
    assert data["fields"]["unit"] == "Ex.: 5 L, 500 ml, pacote com 3."


@pytest.mark.parametrize(
    ("factory", "field", "prefix"),
    [(CategoryFactory, "category", "Product_categories"), (BrandFactory, "brand", "products")],
)
def test_product_table_inside_category_and_brand_has_help(admin_client, factory, field, prefix):
    url = reverse(f"admin:products_{field}_change", args=[factory().pk])

    columns = page_help(admin_client.get(url))["inlines"][prefix]

    assert columns["is_active"] == "Se o produto aparece no catálogo."
    assert len(columns) == 7


def test_user_form_has_help(admin_client):
    data = page_help(admin_client.get(reverse("admin:auth_user_add")))

    assert set(data["fields"]) == {"username", "usable_password", "password1", "password2"}
