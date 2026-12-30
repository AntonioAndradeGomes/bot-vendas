from django.apps.registry import Apps
from django.db import migrations
from django.db.backends.base.schema import BaseDatabaseSchemaEditor


def copy_category(apps: Apps, schema_editor: BaseDatabaseSchemaEditor) -> None:
    product_model = apps.get_model("products", "Product")
    link_model = product_model.categories.through
    links = product_model.objects.exclude(category=None).values_list("pk", "category_id")
    link_model.objects.bulk_create(
        link_model(product_id=product_id, category_id=category_id)
        for product_id, category_id in links
    )


def restore_category(apps: Apps, schema_editor: BaseDatabaseSchemaEditor) -> None:
    """Volta com uma categoria só: a primeira em ordem de nome."""
    for product in apps.get_model("products", "Product").objects.all():
        product.category = product.categories.order_by("name").first()
        product.save(update_fields=["category"])


class Migration(migrations.Migration):
    dependencies = [
        ("products", "0003_product_categories"),
    ]

    operations = [
        migrations.RunPython(copy_category, restore_category),
    ]
