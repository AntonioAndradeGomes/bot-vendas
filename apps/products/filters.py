from typing import cast

from django.contrib.admin.filters import RelatedFieldListFilter
from django.contrib.admin.options import IncorrectLookupParameters
from django.contrib.admin.utils import get_model_from_relation
from django.core.exceptions import ValidationError
from django.db.models import Model, Q, QuerySet
from django.http import HttpRequest


class MultipleRelatedFilter(RelatedFieldListFilter):
    """Filtro do painel que aceita várias opções da mesma relação.

    Dentro do filtro vale "ou": com Cozinha e Banheiro, entra o produto que está em qualquer uma.
    Entre filtros diferentes vale "e". A opção vazia ("Sem marca") pode ser combinada com as outras.
    """

    template = "admin/multiple_filter.html"

    def queryset(self, request: HttpRequest, queryset: QuerySet[Model]) -> QuerySet[Model]:
        condition = Q()
        for lookup, value in self._selected():
            condition |= Q((lookup, value))
        if not condition:
            return queryset

        try:
            # Consulta interna para o produto em duas opções marcadas não aparecer repetido
            matches = queryset.model._default_manager.filter(condition).values("pk")
            return queryset.filter(pk__in=matches)
        except (ValueError, ValidationError) as error:
            raise IncorrectLookupParameters(error) from error

    @property
    def empty_label(self) -> str:
        return f"Sem {get_model_from_relation(self.field)._meta.verbose_name}"

    @property
    def selected_count(self) -> int:
        return len(self._selected())

    def _selected(self) -> list[tuple[str, object]]:
        """Pares de busca e valor marcados, como ("brand__id__exact", "3")."""
        parameters = cast("dict[str, list[object]]", self.used_parameters)
        return [(lookup, value) for lookup, values in parameters.items() for value in values]
