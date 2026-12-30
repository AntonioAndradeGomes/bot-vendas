"""Lê os models registrados no Django e monta os três diagramas. Não consulta o banco."""

import inspect
from collections.abc import Iterable

from django.apps import apps
from django.db import connection, models
from django.db.migrations.recorder import MigrationRecorder

from tools.diagrams.layout import Box, Diagram, Link

type ModelClass = type[models.Model]


def all_diagrams() -> list[Diagram]:
    return [class_diagram(), er_diagram(), database_diagram()]


def class_diagram() -> Diagram:
    boxes: list[Box] = []
    links: list[Link] = []
    for model in _models():
        fields = [*model._meta.local_fields, *model._meta.local_many_to_many]
        key = model._meta.label_lower
        rows = tuple(f"{item.name}: {type(item).__name__}{_optional(item)}" for item in fields)
        methods = (*_methods(model), *_manager_methods(model))
        bases = [base.__name__ for base in model.__bases__ if base is not models.Model]
        subtitle = f"{model._meta.app_label} · herda de {', '.join(bases)}" if bases else ""
        boxes.append(
            Box(
                key,
                model.__name__,
                subtitle or model._meta.app_label,
                tuple(section for section in (rows, methods) if section),
                _is_project(model),
            )
        )
        for base in model.__bases__:
            if issubclass(base, models.Model) and hasattr(base, "_meta") and not _is_abstract(base):
                links.append(Link(key, base._meta.label_lower, "", "", "", inheritance=True))
        links += [
            Link(key, target._meta.label_lower, "", *_ends(item, "*"), row=row)
            for row, item in enumerate(fields)
            if (target := _association(item)) is not None
        ]
    return _diagram("1. Diagrama de classes", boxes, links)


def er_diagram() -> Diagram:
    boxes: list[Box] = []
    links: list[Link] = []
    for model in _models():
        if model._meta.proxy:
            continue
        key = model._meta.label_lower
        rows = tuple(
            f"{'# ' if item.primary_key else '  '}{item.verbose_name}"
            for item in model._meta.local_fields
            if not item.is_relation
        )
        title = str(model._meta.verbose_name)
        boxes.append(
            Box(key, title[:1].upper() + title[1:], model.__name__, (rows,), _is_project(model))
        )
        for item in [*model._meta.local_fields, *model._meta.local_many_to_many]:
            target = _association(item) or _parent(item)
            if target is not None:
                concrete = target._meta.concrete_model or target
                label = str(item.verbose_name)
                links.append(Link(key, concrete._meta.label_lower, label, *_ends(item, "N")))
    return _diagram("2. Entidade-relacionamento (ER)", boxes, links)


def database_diagram() -> Diagram:
    boxes: list[Box] = []
    links: list[Link] = []
    # A tabela das migrações existe no banco, mas o model dela fica fora do registro de apps
    for model in [*_models(include_auto_created=True), MigrationRecorder.Migration]:
        if model._meta.proxy:
            continue
        table = model._meta.db_table
        columns = [item for item in model._meta.local_fields if item.column]
        width = max(len(item.column) for item in columns)
        rows = tuple(_column_row(item, width) for item in columns)
        extras = _indexes_and_constraints(model)
        sections = tuple(section for section in (rows, extras) if section)
        boxes.append(Box(table, table, _table_origin(model), sections, _is_project(model)))
        for row, item in enumerate(columns):
            target = _related(item)
            if target is not None:
                target_table = target._meta.db_table
                links.append(Link(table, target_table, "", *_ends(item, "N"), row=row))
    return _diagram("3. Banco de dados (tabelas)", boxes, links)


def _diagram(title: str, boxes: list[Box], links: list[Link]) -> Diagram:
    boxes.sort(key=lambda box: (not box.is_project, box.key))
    known = {box.key for box in boxes}
    return Diagram(title, tuple(boxes), tuple(link for link in links if link.target in known))


def _models(include_auto_created: bool = False) -> Iterable[ModelClass]:
    return apps.get_models(include_auto_created=include_auto_created)


def _is_project(model: ModelClass) -> bool:
    if model is MigrationRecorder.Migration:
        return False
    return apps.get_app_config(model._meta.app_label).name.startswith("apps.")


def _is_abstract(model: ModelClass) -> bool:
    return model._meta.abstract


def _table_origin(model: ModelClass) -> str:
    if model._meta.auto_created:
        return "tabela de ligação N:N"
    return f"{model._meta.app_label}.{model.__name__}"


def _related(item: models.Field) -> ModelClass | None:
    target = item.related_model
    return target if isinstance(target, type) else None


def _is_parent_link(item: models.Field) -> bool:
    return isinstance(item, models.OneToOneField) and bool(item.remote_field.parent_link)


def _parent(item: models.Field) -> ModelClass | None:
    return _related(item) if _is_parent_link(item) else None


def _association(item: models.Field) -> ModelClass | None:
    """Model ligado pelo campo. Num N:N com tabela própria, a ligação já aparece por ela."""
    if _is_parent_link(item):
        return None
    if isinstance(item, models.ManyToManyField):
        through = item.remote_field.through
        if through is not None and not through._meta.auto_created:
            return None
    return _related(item)


def _ends(item: models.Field, many: str) -> tuple[str, str]:
    """Cardinalidade do lado de quem tem o campo e do lado de quem é referenciado."""
    if isinstance(item, models.ManyToManyField):
        return f"0..{many}", f"0..{many}"
    return "0..1" if item.unique else f"0..{many}", "0..1" if item.null else "1"


def _optional(item: models.Field) -> str:
    return " [0..1]" if item.null else ""


def _public_functions(owner: type) -> list[str]:
    """Métodos escritos na classe, sem os que o Django cria nem as versões assíncronas."""
    return [
        name
        for name, value in vars(owner).items()
        if not name.startswith("_")
        and inspect.isfunction(value)
        and value.__module__ == owner.__module__
        and not inspect.iscoroutinefunction(value)
    ]


def _methods(model: ModelClass) -> tuple[str, ...]:
    owners = [base for base in model.__mro__ if base is model or getattr(base, "_meta", None)]
    # Os métodos de um model concreto ficam na caixa dele, ligada pela herança
    names = [
        name
        for owner in owners
        if owner is model or owner._meta.abstract
        for name in _public_functions(owner)
    ]
    return tuple(f"{name}()" for name in dict.fromkeys(names))


def _manager_methods(model: ModelClass) -> tuple[str, ...]:
    names: list[str] = []
    for manager in model._meta.managers:
        queryset = getattr(manager, "_queryset_class", models.QuerySet)
        for owner in (*type(manager).__mro__, *queryset.__mro__):
            if not owner.__module__.startswith(("django.db.models", "builtins")):
                names += [f"{manager.name}.{name}()" for name in _public_functions(owner)]
    return tuple(dict.fromkeys(names))


def _column_row(item: models.Field, width: int) -> str:
    marks = [
        mark
        for mark, applies in (
            ("PK", item.primary_key),
            ("FK", item.is_relation),
            ("UQ", item.unique and not item.primary_key),
        )
        if applies
    ]
    nullable = "NULL" if item.null else "NOT NULL"
    return f"{' '.join(marks):<5} {item.column:<{width}}  {item.db_type(connection)} {nullable}"


def _indexes_and_constraints(model: ModelClass) -> tuple[str, ...]:
    options = model._meta
    column_of = {item.name: item.column or item.name for item in options.fields}

    def columns(names: Iterable[str]) -> str:
        return f"({', '.join(column_of[name] for name in names)})"

    rows = [f"UQ    {columns(names)}" for names in options.unique_together]
    for constraint in options.constraints:
        if isinstance(constraint, models.CheckConstraint):
            rows.append(f"CHECK {constraint.name}")
        elif isinstance(constraint, models.UniqueConstraint) and constraint.fields:
            rows.append(f"UQ    {columns(constraint.fields)}")
        else:
            rows.append(f"UQ    {constraint.name}")
    for index in options.indexes:
        names = [name for name, _ in index.fields_orders]
        rows.append(f"IDX   {columns(names) if names else index.name}")
    rows += [
        f"IDX   ({item.column})"
        for item in options.local_fields
        if getattr(item, "db_index", False) and not item.unique
    ]
    return tuple(rows)
