"""Posiciona as caixas em colunas e traça as ligações sem passar por cima de nenhuma caixa.

Quem é referenciado fica à esquerda de quem referencia. Uma ligação que pula colunas ganha um lugar
reservado em cada coluna do caminho.
"""

from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from statistics import mean

ROW_HEIGHT = 20.0
CHAR_WIDTH = 9.6
LABEL_CHAR_WIDTH = 8.4
HEADER_HEIGHT = 58.0
PADDING = 10.0
BOX_GAP = 50.0
LANE_HEIGHT = 10.0
TRACK_GAP = 16.0
PORT_GAP = 28.0
LOOP_WIDTH = 30.0
SHELF_WIDTH = 2600.0
COMPONENT_GAP = 90.0

type Point = tuple[float, float]


@dataclass(frozen=True)
class Box:
    key: str
    title: str
    subtitle: str
    sections: tuple[tuple[str, ...], ...]
    is_project: bool


@dataclass(frozen=True)
class Link:
    """Ligação de quem tem a chave estrangeira (source) para quem é referenciado (target)."""

    source: str
    target: str
    label: str
    source_end: str
    target_end: str
    # Linha da primeira seção de onde a ligação sai; sem ela, as saídas são distribuídas na lateral
    row: int | None = None
    inheritance: bool = False

    def text_at(self, key: str) -> str:
        if key == self.source:
            return f"{self.label} {self.source_end}".strip()
        return self.target_end


@dataclass(frozen=True)
class Diagram:
    title: str
    boxes: tuple[Box, ...]
    links: tuple[Link, ...]

    def links_from(self, key: str) -> list[Link]:
        return [link for link in self.links if link.source == key]


@dataclass
class Rect:
    x: float
    y: float
    width: float
    height: float

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def bottom(self) -> float:
        return self.y + self.height

    @property
    def middle(self) -> float:
        return self.y + self.height / 2


@dataclass
class Route:
    link: Link
    points: list[Point]  # Sempre de source para target


@dataclass
class Placement:
    boxes: dict[str, Rect] = field(default_factory=dict)
    routes: list[Route] = field(default_factory=list)
    width: float = 0
    height: float = 0


@dataclass
class Edge:
    link: Link
    left: str
    right: str
    chain: list[str] = field(default_factory=list)


def section_height(rows: Sequence[str]) -> float:
    return len(rows) * ROW_HEIGHT + 2 * PADDING


def box_size(box: Box) -> tuple[float, float]:
    rows = [row for section in box.sections for row in section]
    longest = max(len(text) for text in [box.title, box.subtitle, *rows])
    height = HEADER_HEIGHT + sum(section_height(section) for section in box.sections)
    return longest * CHAR_WIDTH + 2 * PADDING + 10, height


def arrange(diagram: Diagram) -> Placement:
    """Organiza cada grupo de caixas ligadas entre si e põe os grupos lado a lado."""
    result = Placement()
    x = y = shelf_height = 0.0
    for boxes, links in _components(diagram):
        part = _arrange_component(boxes, links)
        if x and x + part.width > SHELF_WIDTH:
            x, y, shelf_height = 0.0, y + shelf_height + COMPONENT_GAP, 0.0
        for key, rect in part.boxes.items():
            result.boxes[key] = Rect(rect.x + x, rect.y + y, rect.width, rect.height)
        for route in part.routes:
            points = [(px + x, py + y) for px, py in route.points]
            result.routes.append(Route(route.link, points))
        shelf_height = max(shelf_height, part.height)
        result.width = max(result.width, x + part.width)
        result.height = max(result.height, y + part.height)
        x += part.width + COMPONENT_GAP
    return result


def _components(diagram: Diagram) -> list[tuple[list[Box], list[Link]]]:
    neighbors: dict[str, set[str]] = defaultdict(set)
    for link in diagram.links:
        neighbors[link.source].add(link.target)
        neighbors[link.target].add(link.source)

    components: list[tuple[list[Box], list[Link]]] = []
    seen: set[str] = set()
    for box in diagram.boxes:
        if box.key in seen:
            continue
        group: set[str] = set()
        pending = [box.key]
        while pending:
            key = pending.pop()
            if key not in group:
                group.add(key)
                pending.extend(neighbors[key])
        seen |= group
        components.append(
            (
                [item for item in diagram.boxes if item.key in group],
                [link for link in diagram.links if link.source in group],
            )
        )
    # Primeiro o que é do projeto; depois, os grupos maiores
    components.sort(key=lambda item: (not any(box.is_project for box in item[0]), -len(item[0])))
    return components


def _ranks(keys: Iterable[str], links: list[Link]) -> dict[str, int]:
    targets: dict[str, list[str]] = defaultdict(list)
    for link in links:
        targets[link.source].append(link.target)
    ranks: dict[str, int] = {}
    visiting: set[str] = set()

    def visit(key: str) -> int:
        if key not in ranks:
            visiting.add(key)
            # Um alvo ainda em visita fecha um ciclo: a ligação é desenhada no sentido contrário
            ranks[key] = max(
                (visit(target) + 1 for target in targets[key] if target not in visiting), default=0
            )
            visiting.discard(key)
        return ranks[key]

    for key in keys:
        visit(key)
    return ranks


def _build_layers(
    boxes: list[Box], links: list[Link]
) -> tuple[list[list[str]], list[Edge], list[Link]]:
    ranks = _ranks([box.key for box in boxes], links)
    loops = [link for link in links if link.source == link.target]
    edges: list[Edge] = []
    for link in links:
        if link.source != link.target:
            left, right = sorted((link.source, link.target), key=lambda key: ranks[key])
            edges.append(Edge(link, left, right))

    # Aproxima cada caixa de quem a referencia, para encurtar as ligações
    for key in sorted(ranks, key=lambda item: -ranks[item]):
        followers = [ranks[edge.right] for edge in edges if edge.left == key]
        if followers:
            ranks[key] = min(followers) - 1

    layers: list[list[str]] = [[] for _ in range(max(ranks.values()) + 1)]
    for box in boxes:
        layers[ranks[box.key]].append(box.key)
    for number, edge in enumerate(edges):
        lanes = [f"@{number}:{rank}" for rank in range(ranks[edge.left] + 1, ranks[edge.right])]
        for rank, lane in enumerate(lanes, start=ranks[edge.left] + 1):
            layers[rank].append(lane)
        edge.chain = [edge.left, *lanes, edge.right]
    return layers, edges, loops


def _arrange_component(boxes: list[Box], links: list[Link]) -> Placement:
    layers, edges, loops = _build_layers(boxes, links)
    before: dict[str, list[str]] = defaultdict(list)
    after: dict[str, list[str]] = defaultdict(list)
    for edge in edges:
        for one, other in zip(edge.chain, edge.chain[1:], strict=False):
            after[one].append(other)
            before[other].append(one)
    _reduce_crossings(layers, before, after)

    rects: dict[str, Rect] = {}
    for box in boxes:
        width, height = box_size(box)
        ports = max(len(before[box.key]), len(after[box.key]))
        rects[box.key] = Rect(0, 0, width, max(height, PORT_GAP * (ports + 1)))
    for layer in layers:
        for lane in layer:
            rects.setdefault(lane, Rect(0, 0, 0, LANE_HEIGHT))
    _place_vertically(layers, before, rects)

    ports = _ports(edges, rects)
    result = Placement(boxes={box.key: rects[box.key] for box in boxes})
    paths: dict[int, list[Point]] = {id(edge): [] for edge in edges}
    x = 0.0
    for rank, layer in enumerate(layers):
        layer_right = x + max(rects[key].width for key in layer)
        for key in layer:
            rects[key].x = x
        hops = [
            (edge, position)
            for edge in edges
            for position, key in enumerate(edge.chain[:-1])
            if key in layer
        ]
        starts = [edge.link.text_at(edge.left) for edge, position in hops if position == 0]
        ends = [
            edge.link.text_at(edge.right)
            for edge, position in hops
            if position == len(edge.chain) - 2
        ]
        first_track = layer_right + _label_space(starts)
        tracks = _tracks(hops, ports)
        for (edge, position), track in zip(hops, tracks, strict=True):
            start, end = ports[id(edge)][position], ports[id(edge)][position + 1]
            left = rects[edge.chain[position]]
            path = paths[id(edge)]
            path.append((left.right if position == 0 else x, start))
            path.extend([(first_track + track * TRACK_GAP, y) for y in (start, end)])
        result.width = layer_right + LOOP_WIDTH * bool(loops)
        x = first_track + len(hops) * TRACK_GAP + _label_space(ends)
        if rank + 1 < len(layers):
            for edge, position in hops:
                if position == len(edge.chain) - 2:
                    paths[id(edge)].append((x, ports[id(edge)][-1]))

    for edge in edges:
        points = _simplify(paths[id(edge)])
        if edge.left != edge.link.source:
            points.reverse()
        result.routes.append(Route(edge.link, points))
    for link in loops:
        rect = rects[link.source]
        start = rect.y + _row_offset(link.row or 0)
        turn = rect.right + LOOP_WIDTH
        top = rect.y + HEADER_HEIGHT / 2
        points = [(rect.right, start), (turn, start), (turn, top), (rect.right, top)]
        result.routes.append(Route(link, points))
    result.height = max(rect.bottom for rect in rects.values())
    return result


def _reduce_crossings(
    layers: list[list[str]], before: dict[str, list[str]], after: dict[str, list[str]]
) -> None:
    """Ordena cada coluna pela posição média das caixas ligadas a ela nas colunas vizinhas."""
    for step in range(6):
        forward = step % 2 == 0
        neighbors = before if forward else after
        ordered = layers if forward else layers[::-1]
        for previous, layer in zip(ordered, ordered[1:], strict=False):
            position = {key: index for index, key in enumerate(previous)}
            current = {key: index for index, key in enumerate(layer)}

            def weight(
                key: str,
                position: dict[str, int] = position,
                current: dict[str, int] = current,
                neighbors: dict[str, list[str]] = neighbors,
            ) -> float:
                linked = [position[item] for item in neighbors[key] if item in position]
                return mean(linked) if linked else current[key]

            layer.sort(key=weight)


def _place_vertically(
    layers: list[list[str]], before: dict[str, list[str]], rects: dict[str, Rect]
) -> None:
    for layer in layers:
        bottom = -BOX_GAP
        for key in layer:
            rect = rects[key]
            linked = [rects[item].middle for item in before[key]]
            wanted = mean(linked) - rect.height / 2 if linked else 0.0
            rect.y = max(wanted, bottom + BOX_GAP)
            bottom = rect.bottom


def _row_offset(row: int) -> float:
    return HEADER_HEIGHT + PADDING + (row + 0.5) * ROW_HEIGHT


def _ports(edges: list[Edge], rects: dict[str, Rect]) -> dict[int, list[float]]:
    """Altura em que cada ligação toca cada item do caminho."""
    ports = {id(edge): [rects[key].middle for key in edge.chain] for edge in edges}
    sides: dict[tuple[str, int], list[Edge]] = defaultdict(list)
    for edge in edges:
        for key, index in ((edge.left, 0), (edge.right, -1)):
            if key == edge.link.source and edge.link.row is not None:
                ports[id(edge)][index] = rects[key].y + _row_offset(edge.link.row)
            else:
                sides[key, index].append(edge)
    for (key, index), touching in sides.items():
        neighbor = 1 if index == 0 else -2
        touching.sort(key=lambda edge: ports[id(edge)][neighbor])
        rect = rects[key]
        for order, edge in enumerate(touching, start=1):
            ports[id(edge)][index] = rect.y + rect.height * order / (len(touching) + 1)
    return ports


def _tracks(hops: list[tuple[Edge, int]], ports: dict[int, list[float]]) -> list[int]:
    """Dá a cada ligação a sua faixa vertical, na ordem que evita cruzamentos entre vizinhas."""

    def order(index: int) -> tuple[bool, float]:
        edge, position = hops[index]
        start, end = ports[id(edge)][position], ports[id(edge)][position + 1]
        goes_down = end > start
        return goes_down, -start if goes_down else start

    tracks = [0] * len(hops)
    for track, index in enumerate(sorted(range(len(hops)), key=order)):
        tracks[index] = track
    return tracks


def _label_space(labels: list[str]) -> float:
    return max((len(label) for label in labels), default=0) * LABEL_CHAR_WIDTH + 60


def _simplify(points: list[Point]) -> list[Point]:
    """Tira pontos repetidos e os que estão no meio de uma reta."""
    result: list[Point] = []
    for point in points:
        if result and result[-1] == point:
            continue
        if len(result) > 1 and any(
            result[-2][axis] == result[-1][axis] == point[axis] for axis in (0, 1)
        ):
            result.pop()
        result.append(point)
    return result
