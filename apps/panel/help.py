"""Textos do "i" de ajuda do painel, ao lado de filtros, colunas, campos e títulos.

A chave é o model e o nome do campo ou da coluna. O nome vazio é a própria página, e
"filter:nome" vale só para o filtro. Sem texto aqui, usa o help_text do model.
"""

from django.core.exceptions import FieldDoesNotExist
from django.db.models import Model
from django.utils.html import strip_tags

CREATED_BY = "Usuário que criou este item pelo painel."
THUMBNAIL = "Miniatura da imagem enviada. O ícone cinza indica que não há imagem."
PRODUCT_COUNT = "Quantos produtos estão ligados a este item, contando os inativos."

HELP_TEXTS: dict[str, dict[str, str]] = {
    "products.product": {
        "": "Tudo que a loja vende. Só os produtos ativos aparecem no catálogo.",
        "name": "Nome que o cliente vê no catálogo.",
        "name_link": "Clique no nome para abrir e editar o produto.",
        "brand": "Marca do produto. É opcional, e cada produto tem no máximo uma.",
        "brand_name": "Marca do produto, se houver.",
        "categories": "Grupos em que o produto aparece. Pode ter várias ou nenhuma.",
        "category_names": "Todas as categorias em que o produto está.",
        "description": "Detalhes do produto para o cliente. É opcional.",
        "sku": "Código interno do produto. Não pode se repetir.",
        "price": "Preço de venda, em reais. Precisa ser maior que zero.",
        "formatted_price": "Preço de venda, em reais.",
        "image": "Foto do produto. É opcional.",
        "image_preview": "Imagem salva hoje. Muda depois que você salvar uma nova.",
        "thumbnail": THUMBNAIL,
        "is_active": "Se o produto aparece no catálogo.",
        "created_by": CREATED_BY,
        "created_at": "Data e hora em que o produto foi criado.",
        "updated_at": "Data e hora da última alteração.",
        "filter:active": "Mostra só os produtos que estão no catálogo ou só os que estão fora.",
        "filter:categories": "Marque uma ou mais. Traz os produtos de qualquer uma delas.",
        "filter:brand": "Marque uma ou mais. Traz os produtos de qualquer uma delas.",
    },
    "products.category": {
        "": "Grupos de produtos, como Cozinha. Um produto pode estar em vários.",
        "name": "Nome da categoria. Não pode se repetir.",
        "product_count": PRODUCT_COUNT,
        "created_by": CREATED_BY,
    },
    "products.brand": {
        "": "Fabricantes dos produtos. Cada produto tem no máximo uma marca.",
        "name": "Nome da marca. Não pode se repetir.",
        "image": "Logo da marca. É opcional.",
        "image_preview": "Imagem salva hoje. Muda depois que você salvar uma nova.",
        "thumbnail": THUMBNAIL,
        "product_count": PRODUCT_COUNT,
        "created_by": CREATED_BY,
    },
    "admin.logentry": {
        "": "Tudo que foi criado, alterado e apagado pelo painel. Só para consulta.",
        "when": "Data e hora da ação, no horário de Brasília.",
        "user": "Quem fez a ação.",
        "action": "O que foi feito: criou, alterou ou apagou.",
        "kind": "O que o item é: produto, categoria, marca, usuário ou grupo.",
        "item": "Nome do item na hora da ação. O link abre o item, se ele ainda existir.",
        "details": "Nas alterações, os campos que mudaram.",
        "action_time": "Data e hora da ação, no horário de Brasília.",
        "content_type": "O que o item é: produto, categoria, marca, usuário ou grupo.",
        "object_id": "Número interno do item.",
        "object_repr": "Nome do item na hora da ação.",
        "action_flag": "O que foi feito: criou, alterou ou apagou.",
        "change_message": "Os campos que mudaram, no formato interno do sistema.",
        "filter:operation": "Marque uma ou mais. Traz os registros de qualquer uma delas.",
        "filter:kind": "Marque um ou mais tipos de item. Traz os registros de qualquer um deles.",
        "filter:user": "Marque uma ou mais pessoas. Traz o que qualquer uma delas fez.",
    },
    "auth.user": {
        "": "Pessoas que entram no painel. Quando alguém sair, desmarque ativo em vez de apagar.",
        "password": "A senha não pode ser vista por ninguém, só trocada.",
        "usable_password": "Desabilite para criar o usuário sem senha de acesso.",
        "password1": "Senha para entrar no painel. As regras estão logo abaixo do campo.",
        "password2": "Repita a senha, para conferir.",
        "first_name": "Nome da pessoa. É opcional.",
        "last_name": "Sobrenome da pessoa. É opcional.",
        "email": "E-mail da pessoa. É opcional.",
        "last_login": "Última vez que a pessoa entrou no painel.",
        "date_joined": "Data e hora em que o usuário foi criado.",
        "filter:is_staff": "Mostra só quem pode ou só quem não pode entrar no painel.",
        "filter:is_superuser": "Mostra só quem tem ou só quem não tem todas as permissões.",
        "filter:is_active": "Mostra só os usuários ativos ou só os desativados.",
        "filter:groups": "Mostra só as pessoas de um grupo.",
    },
    "auth.group": {
        "": "Conjuntos de permissões. Quem entra em um grupo recebe todas as permissões dele.",
        "__str__": "Nome do grupo.",
        "name": "Nome do grupo, como Atendentes. Não pode se repetir.",
        "permissions": "O que as pessoas do grupo podem ver, criar, alterar e apagar.",
    },
}


def help_text(model: type[Model], name: str, *, is_filter: bool = False) -> str:
    """Texto de ajuda, ou vazio quando não há nenhum."""
    texts = HELP_TEXTS.get(model._meta.label_lower, {})
    if is_filter and (text := texts.get(f"filter:{name}")):
        return text
    if text := texts.get(name):
        return text
    try:
        field = model._meta.get_field(name)
    except FieldDoesNotExist:
        return ""
    return strip_tags(str(getattr(field, "help_text", "")))
