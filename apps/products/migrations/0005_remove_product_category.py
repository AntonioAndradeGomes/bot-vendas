from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("products", "0004_copy_category_to_categories"),
    ]

    operations = [
        migrations.RemoveField(model_name="product", name="category"),
    ]
