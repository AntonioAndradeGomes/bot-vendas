"""Transforma os diagramas posicionados em elementos do Excalidraw."""

import json
import zlib
from collections.abc import Sequence

from tools.diagrams.layout import (
    CHAR_WIDTH,
    HEADER_HEIGHT,
    LABEL_CHAR_WIDTH,
    PADDING,
    Box,
    Diagram,
    Point,
    Rect,
    Route,
    arrange,
    section_height,
)

type Element = dict[str, object]

HANDWRITTEN, MONOSPACE = 5, 3
INK, MUTED = "#1e1e1e", "#868e96"
# Traço e fundo do cabeçalho
PROJECT_COLORS = ("#1971c2", "#a5d8ff")
DJANGO_COLORS = ("#868e96", "#e9ecef")
ARROWHEAD = 26.0  # Espaço da ponta da seta, para o texto não ficar sobre ela
AREA_PADDING = 60.0
AREA_GAP = 140.0
AREA_TITLE_HEIGHT = 80.0
CROWFOOT = {
    "0..N": "crowfoot_many",
    "0..1": "crowfoot_one",
    "1": "crowfoot_one",
}


class Canvas:
    """Junta os elementos. Os ids vêm do conteúdo, para o arquivo só mudar quando o model muda."""

    def __init__(self) -> None:
        self.elements: list[Element] = []

    def add(
        self, key: str, kind: str, rect: Rect, group: str | None = None, **extra: object
    ) -> Element:
        number = zlib.crc32(key.encode())
        element: Element = {
            "id": key,
            "type": kind,
            "x": round(rect.x, 1),
            "y": round(rect.y, 1),
            "width": round(rect.width, 1),
            "height": round(rect.height, 1),
            "angle": 0,
            "strokeColor": INK,
            "backgroundColor": "transparent",
            "fillStyle": "solid",
            "strokeWidth": 1,
            "strokeStyle": "solid",
            "roughness": 0,
            "opacity": 100,
            "groupIds": [group] if group else [],
            "frameId": None,
            "roundness": None,
            "seed": number,
            "version": 1,
            "versionNonce": number,
            "isDeleted": False,
            "boundElements": None,
            "updated": 1,
            "link": None,
            "locked": False,
            **extra,
        }
        self.elements.append(element)
        return element

    def text(
        self,
        key: str,
        x: float,
        y: float,
        lines: Sequence[str],
        size: int = 16,
        font: int = MONOSPACE,
        group: str | None = None,
        **extra: object,
    ) -> None:
        content = "\n".join(lines)
        width = max(len(line) for line in lines) * size * CHAR_WIDTH / 16
        self.add(
            key,
            "text",
            Rect(x, y, width, len(lines) * size * 1.25),
            group,
            text=content,
            originalText=content,
            fontSize=size,
            fontFamily=font,
            textAlign="left",
            verticalAlign="top",
            containerId=None,
            autoResize=True,
            lineHeight=1.25,
            **extra,
        )


def render(diagrams: Sequence[Diagram]) -> str:
    canvas = Canvas()
    canvas.text("titulo", 0, -190, ["Bot de vendas: estrutura do banco de dados"], 36, HANDWRITTEN)
    note = "Gerado por: uv run manage.py gerar_diagramas. Não edite: as mudanças feitas aqui somem."
    canvas.text("aviso", 0, -135, [note], strokeColor=MUTED)
    legend = [("projeto", "Projeto", PROJECT_COLORS), ("django", "Django", DJANGO_COLORS)]
    for index, (key, label, (stroke, fill)) in enumerate(legend):
        x = index * 140.0
        swatch = Rect(x, -95, 22, 22)
        canvas.add(f"cor:{key}", "rectangle", swatch, strokeColor=stroke, backgroundColor=fill)
        canvas.text(f"legenda:{key}", x + 32, -94, [label])
    abbreviations = (
        "# identificador   PK chave primária   FK chave estrangeira   UQ único   IDX índice"
    )
    canvas.text("legenda:siglas", 290, -94, [abbreviations], strokeColor=MUTED)

    y = 0.0
    for number, diagram in enumerate(diagrams, start=1):
        y += _draw_area(canvas, f"d{number}", diagram, y) + AREA_GAP
    document = {
        "type": "excalidraw",
        "version": 2,
        "source": "gerar_diagramas",
        "elements": canvas.elements,
        "appState": {"viewBackgroundColor": "#ffffff"},
        "files": {},
    }
    return json.dumps(document, ensure_ascii=False, indent=1) + "\n"


def _draw_area(canvas: Canvas, prefix: str, diagram: Diagram, top: float) -> float:
    placement = arrange(diagram)
    height = placement.height + AREA_TITLE_HEIGHT + 2 * AREA_PADDING
    area = Rect(0, top, placement.width + 2 * AREA_PADDING, height)
    canvas.add(f"{prefix}:area", "rectangle", area, strokeColor="#ced4da", locked=True)
    canvas.text(f"{prefix}:titulo", 30, top + 24, [diagram.title], 28, HANDWRITTEN)

    left, first = AREA_PADDING, top + AREA_PADDING + AREA_TITLE_HEIGHT
    arrows: dict[str, list[str]] = {key: [] for key in placement.boxes}
    for number, route in enumerate(placement.routes):
        for key in {route.link.source, route.link.target}:
            arrows[key].append(f"{prefix}:seta:{number}")
    for box in diagram.boxes:
        rect = placement.boxes[box.key]
        rect = Rect(rect.x + left, rect.y + first, rect.width, rect.height)
        _draw_box(canvas, f"{prefix}:{box.key}", box, rect, arrows[box.key])
    for number, route in enumerate(placement.routes):
        points = [(x + left, y + first) for x, y in route.points]
        _draw_route(canvas, prefix, f"{prefix}:seta:{number}", Route(route.link, points))
    return height


def _draw_box(canvas: Canvas, key: str, box: Box, rect: Rect, arrows: list[str]) -> None:
    stroke, fill = PROJECT_COLORS if box.is_project else DJANGO_COLORS
    group = f"{key}:grupo"
    bound = [{"type": "arrow", "id": arrow} for arrow in arrows] or None
    canvas.add(
        key,
        "rectangle",
        rect,
        strokeColor=stroke,
        backgroundColor="#ffffff",
        boundElements=bound,
        group=group,
    )
    header = Rect(rect.x, rect.y, rect.width, HEADER_HEIGHT)
    canvas.add(
        f"{key}:topo", "rectangle", header, strokeColor=stroke, backgroundColor=fill, group=group
    )
    canvas.text(f"{key}:nome", rect.x + PADDING, rect.y + 8, [box.title], group=group)
    canvas.text(f"{key}:origem", rect.x + PADDING, rect.y + 32, [box.subtitle], 14, group=group)
    y = rect.y + HEADER_HEIGHT
    for number, rows in enumerate(box.sections):
        if number:
            line = Rect(rect.x, y, rect.width, 0)
            _polyline(canvas, f"{key}:linha:{number}", "line", line, stroke, group)
        canvas.text(f"{key}:texto:{number}", rect.x + PADDING, y + PADDING, rows, group=group)
        y += section_height(rows)


def _polyline(canvas: Canvas, key: str, kind: str, rect: Rect, stroke: str, group: str) -> None:
    canvas.add(
        key,
        kind,
        rect,
        strokeColor=stroke,
        points=[[0, 0], [round(rect.width, 1), 0]],
        lastCommittedPoint=None,
        startBinding=None,
        endBinding=None,
        startArrowhead=None,
        endArrowhead=None,
        group=group,
    )


def _draw_route(canvas: Canvas, prefix: str, key: str, route: Route) -> None:
    link, points = route.link, route.points
    x, y = points[0]
    xs, ys = [px for px, _ in points], [py for _, py in points]
    if link.inheritance:
        heads = (None, "triangle_outline")
    elif "*" in link.source_end or "*" in link.target_end:
        heads = (None, "arrow")
    else:
        heads = (CROWFOOT.get(link.source_end), CROWFOOT.get(link.target_end))
    canvas.add(
        key,
        "arrow",
        Rect(x, y, max(xs) - min(xs), max(ys) - min(ys)),
        points=[[round(px - x, 1), round(py - y, 1)] for px, py in points],
        lastCommittedPoint=None,
        startBinding={"elementId": f"{prefix}:{link.source}", "focus": 0, "gap": 1},
        endBinding={"elementId": f"{prefix}:{link.target}", "focus": 0, "gap": 1},
        startArrowhead=heads[0],
        endArrowhead=heads[1],
        elbowed=False,
    )
    _draw_label(canvas, f"{key}:origem", link.text_at(link.source), points[0], points[1])
    _draw_label(canvas, f"{key}:destino", link.target_end, points[-1], points[-2])


def _draw_label(canvas: Canvas, key: str, label: str, end: Point, neighbor: Point) -> None:
    """Escreve sobre a linha, junto da caixa que ela toca."""
    if not label:
        return
    width = len(label) * LABEL_CHAR_WIDTH
    x = end[0] + ARROWHEAD if neighbor[0] > end[0] else end[0] - ARROWHEAD - width
    canvas.text(key, x, end[1] - 20, [label], 14, strokeColor="#495057")
