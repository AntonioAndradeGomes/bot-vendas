from collections.abc import Iterable

from django import template
from django.contrib.admin.filters import ListFilter
from django.contrib.admin.utils import flatten
from django.contrib.admin.views.main import ChangeList
from django.db.models import Model
from django.template import Context
from django.utils.html import json_script
from django.utils.safestring import SafeString

from apps.panel.help import help_text

register = template.Library()


def filter_name(spec: ListFilter) -> str:
    """Nome do campo filtrado, ou o parâmetro dos filtros feitos à mão."""
    return getattr(spec, "field_path", None) or str(getattr(spec, "parameter_name", ""))


@register.inclusion_tag("admin/_help_icon.html")
def filter_help(cl: ChangeList, spec: ListFilter) -> dict[str, str]:
    return {"text": help_text(cl.model, filter_name(spec), is_filter=True)}


@register.simple_tag(takes_context=True)
def help_data(context: Context) -> SafeString:
    """Ajuda das colunas e dos campos da página, para o ajuda.js colocar os ícones."""
    data: dict[str, object] = {}
    if cl := context.get("cl"):
        data["page"] = help_text(cl.model, "")
        data["columns"] = _texts(cl.model, cl.list_display)
    if adminform := context.get("adminform"):
        fields = [name for _, options in adminform.fieldsets for name in flatten(options["fields"])]
        data["fields"] = _texts(context["opts"].model, fields)
    data["inlines"] = {
        inline.formset.prefix: _texts(
            # Tabelas de ligação dizem em help_model de quem são as colunas
            getattr(inline.opts, "help_model", inline.opts.model),
            [name for _, options in inline.fieldsets for name in flatten(options["fields"])],
        )
        for inline in context.get("inline_admin_formsets") or []
    }
    return json_script(data, "panel-help")


def _texts(model: type[Model], names: Iterable[object]) -> dict[str, str]:
    texts = {str(name): help_text(model, str(name)) for name in names}
    return {name: text for name, text in texts.items() if text}
