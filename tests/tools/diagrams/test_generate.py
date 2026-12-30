import json
from io import StringIO

import pytest
from django.apps import apps
from django.core.management import call_command

from tools.diagrams.layout import Box, Diagram, Link, arrange
from tools.diagrams.management.commands import gerar_diagramas
from tools.diagrams.schema import class_diagram, database_diagram, er_diagram

# Sem django_db: o comando lê os models e não pode depender do banco.


def rows_of(diagram, key):
    box = next(box for box in diagram.boxes if box.key == key)
    return [" ".join(row.split()) for section in box.sections for row in section]


def links_of(diagram, source):
    return {(link.target, link.source_end, link.target_end) for link in diagram.links_from(source)}


def test_database_has_every_table_including_django_ones():
    tables = {box.key for box in database_diagram().boxes}

    expected = {model._meta.db_table for model in apps.get_models(include_auto_created=True)}
    assert tables == expected | {"django_migrations"}
    assert {"auth_user", "django_session", "products_product_categories"} <= tables


def test_database_shows_columns_keys_indexes_and_constraints():
    rows = rows_of(database_diagram(), "products_product")

    assert "PK id integer NOT NULL" in rows
    assert "FK brand_id bigint NULL" in rows
    assert "UQ sku varchar(40) NOT NULL" in rows
    assert "IDX (active, name)" in rows
    assert "CHECK product_price_positive" in rows


def test_class_diagram_shows_attributes_and_methods():
    rows = rows_of(class_diagram(), "products.product")

    assert "price: DecimalField" in rows
    assert "categories: ManyToManyField" in rows
    assert "category_names()" in rows
    assert "objects.active()" in rows


def test_er_shows_cardinalities():
    links = links_of(er_diagram(), "products.product")

    assert links == {("products.brand", "0..N", "0..1"), ("products.category", "0..N", "0..N")}


def test_layout_handles_cycles_self_references_and_never_overlaps():
    boxes = tuple(Box(key, key, "", (("id", "a", "b"),), True) for key in "abcde")
    pairs = ["ab", "ba", "bc", "ac", "dd", "da"]
    links = tuple(Link(source, target, "", "N", "1", row=1) for source, target in pairs)

    placed = arrange(Diagram("teste", boxes, links))

    assert len(placed.routes) == len(links)
    rects = list(placed.boxes.values())
    assert len(rects) == 5
    for i, one in enumerate(rects):
        for other in rects[i + 1 :]:
            assert (
                one.right <= other.x
                or other.right <= one.x
                or one.bottom <= other.y
                or other.bottom <= one.y
            )


def test_command_writes_a_valid_and_stable_file(tmp_path):
    target = tmp_path / "novo" / "banco.excalidraw"

    call_command("gerar_diagramas", output=target, stdout=StringIO())
    first = target.read_bytes()
    out = StringIO()
    call_command("gerar_diagramas", output=target, stdout=out)

    assert target.read_bytes() == first
    assert "já estava atualizado" in out.getvalue()
    elements = json.loads(first)["elements"]
    ids = [element["id"] for element in elements]
    assert len(ids) == len(set(ids))
    texts = "\n".join(element.get("text", "") for element in elements)
    for expected in ("Diagrama de classes", "Entidade-relacionamento", "Banco de dados"):
        assert expected in texts


def test_failure_keeps_the_previous_file(tmp_path, monkeypatch):
    target = tmp_path / "banco.excalidraw"
    target.write_text("anterior", encoding="utf-8")

    def fail():
        raise RuntimeError("model quebrado")

    monkeypatch.setattr(gerar_diagramas, "all_diagrams", fail)
    with pytest.raises(RuntimeError):
        call_command("gerar_diagramas", output=target)

    assert target.read_text(encoding="utf-8") == "anterior"
