from django.contrib import admin
from django.contrib.admin.models import ADDITION, CHANGE, DELETION, LogEntry
from django.contrib.contenttypes.models import ContentType
from django.db.models import Exists, Model, OuterRef, QuerySet
from django.http import HttpRequest
from django.utils import timezone
from django.utils.html import format_html
from django.utils.safestring import SafeString
from django.utils.text import capfirst

# Texto, cor e ícone de cada ação
ACTIONS = {
    ADDITION: ("Criou", "success", "fa-plus"),
    CHANGE: ("Alterou", "primary", "fa-pen"),
    DELETION: ("Apagou", "danger", "fa-trash"),
}


class KindFilter(admin.SimpleListFilter):
    """Tipo do item, só com os que aparecem no histórico."""

    title = "tipo"
    parameter_name = "kind"

    def lookups(self, request: HttpRequest, model_admin: admin.ModelAdmin) -> list[tuple[str, str]]:
        kinds = ContentType.objects.filter(logentry__isnull=False).distinct()
        options = [(f"{kind.app_label}.{kind.model}", capfirst(kind.name)) for kind in kinds]
        return sorted(options, key=lambda option: option[1])

    def queryset(self, request: HttpRequest, queryset: QuerySet[LogEntry]) -> QuerySet[LogEntry]:
        value = self.value()
        if not value:
            return queryset
        app_label, _, model = value.partition(".")
        return queryset.filter(content_type__app_label=app_label, content_type__model=model)


@admin.register(LogEntry)
class LogEntryAdmin(admin.ModelAdmin):
    """Tudo que foi criado, alterado e apagado pelo painel. Só para consulta.

    Como ninguém pode apagar um registro, o painel também recusa apagar um usuário que tenha
    histórico, o que levaria os registros junto.
    """

    list_display = ["when", "user", "action", "kind", "item", "details"]
    list_display_links = None
    list_filter = ["action_flag", KindFilter, ("user", admin.RelatedOnlyFieldListFilter)]
    list_per_page = 50
    list_select_related = ["user", "content_type"]
    search_fields = ["object_repr", "user__username", "user__first_name", "user__last_name"]
    search_help_text = "Item ou usuário"
    date_hierarchy = "action_time"
    ordering = ["-action_time", "-pk"]
    actions = None

    def get_queryset(self, request: HttpRequest) -> QuerySet[LogEntry]:
        deletions = LogEntry.objects.filter(
            content_type=OuterRef("content_type"),
            object_id=OuterRef("object_id"),
            action_flag=DELETION,
        )
        return super().get_queryset(request).annotate(was_deleted=Exists(deletions))

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_change_permission(self, request: HttpRequest, obj: Model | None = None) -> bool:
        return False

    def has_delete_permission(self, request: HttpRequest, obj: Model | None = None) -> bool:
        return False

    @admin.display(description="data e hora", ordering="action_time")
    def when(self, obj: LogEntry) -> str:
        return timezone.localtime(obj.action_time).strftime("%d/%m/%Y %H:%M:%S")

    @admin.display(description="ação", ordering="action_flag")
    def action(self, obj: LogEntry) -> SafeString:
        text, color, icon = ACTIONS[obj.action_flag]
        return format_html(
            '<span class="badge text-bg-{}"><i class="fas {}" aria-hidden="true"></i> {}</span>',
            color,
            icon,
            text,
        )

    @admin.display(description="tipo")
    def kind(self, obj: LogEntry) -> str:
        return capfirst(obj.content_type.name) if obj.content_type else "-"

    @admin.display(description="item", ordering="object_repr")
    def item(self, obj: LogEntry) -> str:
        url = None if getattr(obj, "was_deleted", False) else obj.get_admin_url()
        if not url:
            return obj.object_repr
        return format_html('<a href="{}">{}</a>', url, obj.object_repr)

    @admin.display(description="informações")
    def details(self, obj: LogEntry) -> str:
        return obj.get_change_message() or "-"
