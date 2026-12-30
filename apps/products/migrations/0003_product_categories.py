import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """Cria as categorias múltiplas. A 0004 copia os dados e a 0005 remove a categoria única."""

    dependencies = [
        ("products", "0002_brand"),
    ]

    operations = [
        # Libera o nome "products" em Category para o campo novo
        migrations.AlterField(
            model_name="product",
            name="category",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="+",
                to="products.category",
                verbose_name="categoria",
            ),
        ),
        migrations.AddField(
            model_name="product",
            name="categories",
            field=models.ManyToManyField(
                blank=True,
                related_name="products",
                to="products.category",
                verbose_name="categorias",
            ),
        ),
    ]
