from ion import *
import kandinsky
import time
import menu

SCREEN_W = 320
SCREEN_H = 222
TOOLBAR_H = 18
CANVAS_H = SCREEN_H - TOOLBAR_H

TAILLE_MIN, TAILLE_MAX, MAX_PTS, TTC = 4, 40, 500, 0.18
state = {}
points = []

defaults = {
    "bg_color": (255, 255, 255), "draw_color": (0, 0, 0),
    "w": 20, "h": 20, "cursor_x": 160, "cursor_y": 100,
    "mode": "draw", "running": True, "line_start": None,
}
for key in defaults:
    if key not in state:
        state[key] = defaults[key]

MODE_LABELS = {"draw": "DRAW", "erase": "ERASE", "line": "LINE",
               "fill": "FILL", "pipette": "PICK"}
MODE_COLORS = {"draw": (0, 150, 255), "erase": (220, 80, 80),
               "line": (80, 200, 80), "fill": (255, 165, 0),
               "pipette": (180, 0, 255)}
MODES_LIST = ["draw", "erase", "line", "fill", "pipette"]


def S(key):
    return state[key]


def SET(key, value):
    state[key] = value


def axis_count(limit, size):
    # Include the last position even when size does not divide the canvas.
    return (limit + size - 1) // size + 1


def axis_pos(index, limit, size):
    return min(index * size, limit)


def axis_index(pos, limit, size):
    if pos >= limit:
        return axis_count(limit, size) - 1
    return max(0, min((pos + size // 2) // size,
                      axis_count(limit, size) - 1))


def normalize_cursor():
    size = max(1, min(int(S("w")), SCREEN_W, CANVAS_H))
    SET("w", size)
    SET("h", size)
    for key, extent in (("cursor_x", SCREEN_W), ("cursor_y", CANVAS_H)):
        limit = extent - size
        i = axis_index(S(key), limit, size)
        SET(key, axis_pos(i, limit, size))


def move_cursor(dx, dy):
    size = S("w")
    for key, extent, delta in (("cursor_x", SCREEN_W, dx),
                               ("cursor_y", CANVAS_H, dy)):
        limit = extent - size
        i = axis_index(S(key), limit, size)
        i = max(0, min(i + delta, axis_count(limit, size) - 1))
        SET(key, axis_pos(i, limit, size))


def intersects(p, x, y, w, h):
    return p[0] < x + w and x < p[0] + p[2] and p[1] < y + h and y < p[1] + p[3]


def hit_index():
    # Pick the visible rectangle under the cursor centre. Fall back to overlap.
    x, y, w, h = S("cursor_x"), S("cursor_y"), S("w"), S("h")
    mx, my = x + w // 2, y + h // 2
    fallback = -1
    for i in range(len(points) - 1, -1, -1):
        p = points[i]
        if p[0] <= mx < p[0] + p[2] and p[1] <= my < p[1] + p[3]:
            return i
        if fallback < 0 and intersects(p, x, y, w, h):
            fallback = i
    return fallback


def exact_top_index(x, y, w, h):
    # Only reuse a rectangle if no later rectangle overlaps the area.
    for i in range(len(points) - 1, -1, -1):
        p = points[i]
        if intersects(p, x, y, w, h):
            if p[0] == x and p[1] == y and p[2] == w and p[3] == h:
                return i
            return -1
    return -1


def put_rect(x, y, w, h, color):
    i = exact_top_index(x, y, w, h)
    if i >= 0:
        points[i] = (x, y, w, h, color)
        return True
    if len(points) >= MAX_PTS:
        return False
    points.append((x, y, w, h, color))
    return True


def draw_region(x, y, w, h):
    # Restore only the portion of the canvas covered by the old cursor.
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(SCREEN_W, x + w), min(CANVAS_H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    kandinsky.fill_rect(x0, y0, x1 - x0, y1 - y0, S("bg_color"))
    for p in points:
        if intersects(p, x0, y0, x1 - x0, y1 - y0):
            l, t = max(x0, p[0]), max(y0, p[1])
            r, b = min(x1, p[0] + p[2]), min(y1, p[1] + p[3])
            kandinsky.fill_rect(l, t, r - l, b - t, p[4])


def draw_toolbar():
    y = CANVAS_H
    bg = (40, 40, 40)
    mode = S("mode")
    kandinsky.fill_rect(0, y, SCREEN_W, TOOLBAR_H, bg)
    kandinsky.fill_rect(3, y + 3, 12, 12, (180, 180, 180))
    kandinsky.fill_rect(4, y + 4, 10, 10, S("draw_color"))
    kandinsky.draw_string("S:%d" % S("w"), 19, y + 4, (220, 220, 220), bg)
    label = "LINE*" if mode == "line" and S("line_start") is not None else MODE_LABELS[mode]
    kandinsky.draw_string(label, 88, y + 4, MODE_COLORS[mode], bg)
    col = (255, 80, 80) if len(points) >= MAX_PTS * 0.9 else (160, 160, 160)
    kandinsky.draw_string("%d/%d" % (len(points), MAX_PTS), 195, y + 4, col, bg)


def draw_cursor():
    x, y, w, h = S("cursor_x"), S("cursor_y"), S("w"), S("h")
    c = MODE_COLORS[S("mode")]
    # All four edges stay inside the cursor rectangle.
    kandinsky.fill_rect(x, y, w, 1, c)
    kandinsky.fill_rect(x, y + h - 1, w, 1, c)
    kandinsky.fill_rect(x, y, 1, h, c)
    kandinsky.fill_rect(x + w - 1, y, 1, h, c)
    start = S("line_start")
    if start is not None:
        lx, ly = start
        kandinsky.fill_rect(lx, ly + h // 2, w, 1, (255, 220, 0))
        kandinsky.fill_rect(lx + w // 2, ly, 1, h, (255, 220, 0))


def refresh():
    draw_region(0, 0, SCREEN_W, CANVAS_H)
    draw_cursor()
    draw_toolbar()


def info(message):
    menu.draw_info("Info", message)


def action_draw():
    if not put_rect(S("cursor_x"), S("cursor_y"), S("w"), S("h"), S("draw_color")):
        info("Max %d pts!" % MAX_PTS)


def action_erase():
    i = hit_index()
    if i >= 0:
        del points[i]


def action_pipette():
    i = hit_index()
    SET("draw_color", points[i][4] if i >= 0 else S("bg_color"))


def action_clear():
    if menu.draw_info("Clear", "Delete everything?", choices=True) == 0:
        del points[:]
        SET("line_start", None)


def action_line():
    x, y, w, h = S("cursor_x"), S("cursor_y"), S("w"), S("h")
    start = S("line_start")
    if start is None:
        SET("line_start", (x, y))
        return
    # Bresenham interpolation in grid indices, including the edge positions.
    mx, my = SCREEN_W - w, CANVAS_H - h
    x0, y0 = axis_index(start[0], mx, w), axis_index(start[1], my, h)
    x1, y1 = axis_index(x, mx, w), axis_index(y, my, h)
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        px, py = axis_pos(x0, mx, w), axis_pos(y0, my, h)
        if not put_rect(px, py, w, h, S("draw_color")):
            info("Point limit reached.")
            break
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    SET("line_start", None)


def color_at(x, y):
    for i in range(len(points) - 1, -1, -1):
        p = points[i]
        if p[0] <= x < p[0] + p[2] and p[1] <= y < p[1] + p[3]:
            return p[4]
    return S("bg_color")


def action_fill():
    # Grid fill uses the visible colour at each cell centre.
    # A byte per cell tracks the region before any paint is changed.
    w, h = S("w"), S("h")
    mx, my = SCREEN_W - w, CANVAS_H - h
    nx, ny = axis_count(mx, w), axis_count(my, h)
    ix = axis_index(S("cursor_x"), mx, w)
    iy = axis_index(S("cursor_y"), my, h)
    def cell_color(a, b):
        return color_at(axis_pos(a, mx, w) + w // 2,
                        axis_pos(b, my, h) + h // 2)
    target, color = cell_color(ix, iy), S("draw_color")
    if target == color:
        return
    marks = bytearray(nx * ny)
    stack = [iy * nx + ix]
    marks[iy * nx + ix] = 1
    while stack:
        n = stack.pop()
        a, b = n % nx, n // nx
        if cell_color(a, b) != target:
            marks[n] = 1
            continue
        for aa, bb in ((a-1, b), (a+1, b), (a, b-1), (a, b+1)):
            if 0 <= aa < nx and 0 <= bb < ny:
                k = bb * nx + aa
                if marks[k] == 0:
                    marks[k] = 2
                    stack.append(k)
        marks[n] = 3
    needed = 0
    for n in range(nx * ny):
        if marks[n] == 3:
            # Conservative bound: edge cells can overlap after earlier writes.
            needed += 1
    if needed > MAX_PTS - len(points):
        info("Not enough points for fill.")
        return
    for n in range(nx * ny):
        if marks[n] == 3:
            put_rect(axis_pos(n % nx, mx, w), axis_pos(n // nx, my, h), w, h, color)


def cycle_mode(direction):
    i = MODES_LIST.index(S("mode"))
    SET("mode", MODES_LIST[(i + direction) % len(MODES_LIST)])
    SET("line_start", None)


KEYS = (KEY_TOOLBOX, KEY_OK, KEY_BACKSPACE, KEY_RIGHT, KEY_LEFT,
        KEY_UP, KEY_DOWN, KEY_SHIFT, KEY_FOUR, KEY_SIX)


def wait_for_input_release():
    while any(keydown(k) for k in KEYS):
        time.sleep(0.01)


def main_menu():
    selected = 0
    while True:
        opts = menu.draw_menu("Menu", [
            {"type": "classic", "text": "Color"},
            {"type": "cursor", "value_id": 1, "text": "Scale",
             "value": S("w"), "min_value": TAILLE_MIN,
             "max_value": TAILLE_MAX, "step": 2},
            {"type": "classic", "text": "Mode"},
            {"type": "classic", "text": "Clear"}], index_selected=selected)
        if opts is None:
            return

        for option in opts[1]:
            if option["id"] == 1 and option["value"] != S("w"):
                SET("w", option["value"])
                normalize_cursor()
                SET("line_start", None)

        if opts[0] is None or opts[0] == -1:
            return
        selected = opts[0]
        if selected == 1:
            return
        if selected == 0:
            result = menu.draw_menu("Colors", [
                {"type": "color_picker", "text": "Brush color", "value_id": 1,
                 "value": S("draw_color")},
                {"type": "color_picker", "text": "Background color", "value_id": 2,
                 "value": S("bg_color")}], left_arrow=True)
            if result is None or result[0] is None or result[0] == -1:
                continue
            for option in result[1]:
                if option["id"] == 1:
                    SET("draw_color", option["value"])
                elif option["id"] == 2:
                    SET("bg_color", option["value"])
            return
        if selected == 2:
            names = ("Draw", "Erase", "Line", "Picker", "Fill")
            values = ("draw", "erase", "line", "pipette", "fill")
            result = menu.draw_menu("Mode", [
                {"type": "classic", "text": names[i], "value": values[i]}
                for i in range(len(names))], left_arrow=True)
            if result is None or result[0] is None or result[0] == -1:
                continue
            SET("mode", values[result[0]])
            SET("line_start", None)
            return
        if selected == 3:
            action_clear()
            return


def run():
    normalize_cursor()
    if S("mode") not in MODES_LIST:
        SET("mode", "draw")
    SET("line_start", None)
    refresh()
    while S("running"):
        key = None
        for k in KEYS:
            if keydown(k):
                key = k
                break
        if key is None:
            time.sleep(0.01)
            continue
        wait_for_input_release()
        if key in (KEY_RIGHT, KEY_LEFT, KEY_UP, KEY_DOWN):
            old_x, old_y = S("cursor_x"), S("cursor_y")
            move_cursor(1 if key == KEY_RIGHT else -1 if key == KEY_LEFT else 0,
                        1 if key == KEY_DOWN else -1 if key == KEY_UP else 0)
            draw_region(old_x, old_y, S("w"), S("h"))
            draw_cursor()
            continue
        if key == KEY_TOOLBOX:
            main_menu()
            wait_for_input_release()
        elif key == KEY_OK:
            mode = S("mode")
            if mode == "draw":
                action_draw()
            elif mode == "erase":
                action_erase()
            elif mode == "pipette":
                action_pipette()
            elif mode == "line":
                action_line()
            elif mode == "fill":
                action_fill()
        elif key == KEY_BACKSPACE:
            if S("line_start") is not None:
                SET("line_start", None)
            else:
                action_erase()
        elif key == KEY_SHIFT:
            SET("mode", "erase" if S("mode") == "draw" else "draw")
            SET("line_start", None)
        elif key == KEY_FOUR:
            cycle_mode(-1)
        elif key == KEY_SIX:
            cycle_mode(1)
        refresh()


run()