"""A small two-layer grid router for simple through-hole boards.

Nets are routed one connection at a time with A* on a square grid. Pads of
other nets, earlier tracks and the board edge are inflated by clearance plus
half the track width, so a path through free cells keeps its clearance.
KiCad's design rule check remains the final judge.
"""
import heapq
import math

import pcbnew

TOP, BOTTOM = 0, 1
LAYERS = (pcbnew.F_Cu, pcbnew.B_Cu)


class Router:
    def __init__(self, board, origin, width, height, grid=0.25, clearance=0.3,
                 edge=0.8, via_cost=12.0, bottom_cost=2.0):
        self.board, self.origin = board, origin
        self.g, self.clear, self.edge = grid, clearance, edge
        self.nx, self.ny = int(width / grid) + 1, int(height / grid) + 1
        self.via_cost, self.bottom_cost = via_cost, bottom_cost
        self.obstacles = []   # (layer or None, net, shape) shapes in board mm
        self.pad_refs = []    # reference of each obstacle, None for vias
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                self.obstacles.append((self._pad_layers(pad), pad.GetNetname(), self._pad_shape(pad)))
                self.pad_refs.append(fp.GetReference())
        self.tracks = []      # (layer, net, x1, y1, x2, y2, width)

    # -- geometry -------------------------------------------------------
    def _mm(self, v):
        return pcbnew.ToMM(v.x) - self.origin[0], pcbnew.ToMM(v.y) - self.origin[1]

    def _pad_layers(self, pad):
        layers = pad.GetLayerSet()
        on = [i for i, l in enumerate(LAYERS) if layers.Contains(l)]
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            on = [TOP, BOTTOM]
        return on

    def _pad_shape(self, pad):
        x, y = self._mm(pad.GetPosition())
        bbox = pad.GetBoundingBox()
        w, h = pcbnew.ToMM(bbox.GetWidth()), pcbnew.ToMM(bbox.GetHeight())
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            d = pcbnew.ToMM(pad.GetDrillSize().x)
            w = h = max(w, d)
        return ("rect", x, y, w / 2, h / 2)

    @staticmethod
    def _seg_dist(px, py, x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        if dx == dy == 0:
            return math.hypot(px - x1, py - y1)
        t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
        return math.hypot(px - x1 - t * dx, py - y1 - t * dy)

    def _blocked(self, net, width):
        """Cells blocked for `net` with a track of `width`, per layer."""
        half = width / 2
        blocked = [set(), set()]
        for layers, other, (_, x, y, hw, hh) in self.obstacles:
            if other == net and other != "":
                continue
            m = self.clear + half
            for i in self._cells_in_rect(x - hw - m, y - hh - m, x + hw + m, y + hh + m):
                for l in layers:
                    blocked[l].add(i)
        for l, other, x1, y1, x2, y2, w in self.tracks:
            if other == net:
                continue
            m = self.clear + half + w / 2
            for (cx, cy) in self._cells_in_rect(min(x1, x2) - m, min(y1, y2) - m,
                                                max(x1, x2) + m, max(y1, y2) + m):
                if self._seg_dist(cx * self.g, cy * self.g, x1, y1, x2, y2) < m:
                    blocked[l].add((cx, cy))
        e = self.edge + half
        for cx in range(self.nx):
            for cy in range(self.ny):
                x, y = cx * self.g, cy * self.g
                if x < e or y < e or x > (self.nx - 1) * self.g - e or y > (self.ny - 1) * self.g - e:
                    blocked[0].add((cx, cy))
                    blocked[1].add((cx, cy))
        return blocked

    def _cells_in_rect(self, x0, y0, x1, y1):
        for cx in range(max(0, math.ceil(x0 / self.g)), min(self.nx, math.floor(x1 / self.g) + 1)):
            for cy in range(max(0, math.ceil(y0 / self.g)), min(self.ny, math.floor(y1 / self.g) + 1)):
                yield cx, cy

    def _pad_cells(self, net, refs=None):
        cells = []
        for (layers, other, (_, x, y, hw, hh)), ref in zip(self.obstacles, self.pad_refs):
            if other == net and ref is not None and (refs is None or ref in refs):
                cells.append([(c, l) for c in self._cells_in_rect(x - hw * .6, y - hh * .6,
                                                                  x + hw * .6, y + hh * .6) for l in layers])
        return cells

    # -- routing --------------------------------------------------------
    def _track_cells(self, net):
        """Cells on the centre line of existing tracks of `net`."""
        cells = set()
        for l, other, x1, y1, x2, y2, _ in self.tracks:
            if other != net:
                continue
            n = max(1, int(math.hypot(x2 - x1, y2 - y1) / self.g))
            for k in range(n + 1):
                cells.add(((round((x1 + (x2 - x1) * k / n) / self.g),
                            round((y1 + (y2 - y1) * k / n) / self.g)), l))
        return cells

    def route(self, net, width, layers=(TOP, BOTTOM), refs=None):
        """Connect the pads of `net` (only those on `refs`, if given) and any
        existing copper of the net into one tree."""
        groups = self._pad_cells(net, refs)
        existing = self._track_cells(net)
        if existing:
            tree, remaining = set(existing), groups
        else:
            if len(groups) < 2:
                return
            tree, remaining = set(groups[0]), groups[1:]
        blocked = self._blocked(net, width)
        via_blocked = self._blocked(net, 0.8)  # vias are 0.8 mm across
        while remaining:
            # Connect the target nearest to the tree first.
            def gap(group):
                return min(abs(a[0][0] - b[0][0]) + abs(a[0][1] - b[0][1]) for a in group for b in tree)
            remaining.sort(key=gap)
            target = remaining.pop(0)
            path = self._astar(tree, set(target), blocked, layers, via_blocked)
            if path is None:
                raise RuntimeError(f"could not route {net}")
            tree.update(path)
            tree.update(target)
            self._commit(net, width, path)

    def _astar(self, sources, targets, blocked, layers, via_blocked):
        tcells = [c for c, _ in targets]
        tx = sum(c[0] for c in tcells) / len(tcells)
        ty = sum(c[1] for c in tcells) / len(tcells)

        def h(c):
            return math.hypot(c[0] - tx, c[1] - ty)

        start = [(c, l) for c, l in sources if l in layers]
        frontier = [(h(c), 0.0, (c, l)) for c, l in start]
        heapq.heapify(frontier)
        came = {s: None for s in start}
        cost = {s: 0.0 for s in start}
        steps = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1),
                 (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
        while frontier:
            _, g, node = heapq.heappop(frontier)
            if g > cost.get(node, 1e18):
                continue
            (cx, cy), l = node
            if node in targets:
                path = []
                while node is not None:
                    path.append(node)
                    node = came[node]
                return path[::-1]
            mult = self.bottom_cost if l == BOTTOM else 1.0
            moves = []
            for dx, dy, c in steps:
                n = (cx + dx, cy + dy)
                if dx and dy and ((cx + dx, cy) in blocked[l] or (cx, cy + dy) in blocked[l]):
                    continue
                moves.append(((n, l), c * mult))
            for other in layers:
                if other != l:
                    moves.append((((cx, cy), other), self.via_cost))
            for nxt, step in moves:
                (nx_, ny_), nl = nxt
                if not (0 <= nx_ < self.nx and 0 <= ny_ < self.ny):
                    continue
                if (nx_, ny_) in blocked[nl] and nxt not in targets:
                    continue
                if nl != l and ((cx, cy) in via_blocked[0] or (cx, cy) in via_blocked[1]):
                    continue
                # Small penalty for changing direction keeps tracks straight.
                prev = came.get(node)
                turn = 0.0
                if prev is not None and prev[1] == l and nl == l:
                    if (nx_ - cx, ny_ - cy) != (cx - prev[0][0], cy - prev[0][1]):
                        turn = 0.6
                ng = g + step + turn
                if ng < cost.get(nxt, 1e18):
                    cost[nxt] = ng
                    came[nxt] = node
                    heapq.heappush(frontier, (ng + h((nx_, ny_)), ng, nxt))
        return None

    def _commit(self, net, width, path):
        """Turn a cell path into KiCad tracks and vias, merging straight runs."""
        nets = self.board.GetNetsByName()
        netinfo = nets[net]
        pts = [((c[0] * self.g, c[1] * self.g), l) for c, l in path]
        run = [pts[0]]

        def flush(run):
            if len(run) < 2:
                return
            simplified = [run[0][0]]
            for i in range(1, len(run) - 1):
                (x0, y0), (x1, y1), (x2, y2) = simplified[-1], run[i][0], run[i + 1][0]
                if abs((x1 - x0) * (y2 - y1) - (y1 - y0) * (x2 - x1)) > 1e-9:
                    simplified.append((x1, y1))
            simplified.append(run[-1][0])
            layer = run[0][1]
            for (x1, y1), (x2, y2) in zip(simplified, simplified[1:]):
                t = pcbnew.PCB_TRACK(self.board)
                t.SetStart(pcbnew.VECTOR2I_MM(self.origin[0] + x1, self.origin[1] + y1))
                t.SetEnd(pcbnew.VECTOR2I_MM(self.origin[0] + x2, self.origin[1] + y2))
                t.SetWidth(pcbnew.FromMM(width))
                t.SetLayer(LAYERS[layer])
                t.SetNet(netinfo)
                self.board.Add(t)
                self.tracks.append((layer, net, x1, y1, x2, y2, width))

        for p in pts[1:]:
            if p[1] != run[-1][1]:
                flush(run)
                x, y = p[0]
                v = pcbnew.PCB_VIA(self.board)
                v.SetPosition(pcbnew.VECTOR2I_MM(self.origin[0] + x, self.origin[1] + y))
                v.SetWidth(pcbnew.FromMM(0.8))
                v.SetDrill(pcbnew.FromMM(0.4))
                v.SetNet(netinfo)
                self.board.Add(v)
                self.obstacles.append(([TOP, BOTTOM], net, ("rect", x, y, 0.4, 0.4)))
                self.pad_refs.append(None)
                run = [p]
            else:
                run.append(p)
        flush(run)
