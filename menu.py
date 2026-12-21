import kandinsky
from ion import *
import time

# Ups/Eps
ups = 0
if hasattr(kandinsky, 'draw_circle') or hasattr(kandinsky, 'get_palette'):
    ups = 1
elif hasattr(kandinsky, 'get_keys') or hasattr(kandinsky, 'wait_vblank'):
    ups = 2

# Time to press
ttp = 0.1

# Positif and width
nmw_width = 320
nmw_height = 240
start_w = 30
start_h = 20
width = 260
opt_width = 40

# Kandinsky 
def draw_line(x, y, x2, y2, color):
    if ups:
        kandinsky.draw_line(x, y, x2, y2, color)
    else:
        if y == y2:
            kandinsky.fill_rect(min(x, x2), y, abs(x2 - x) + 1, 1, color)
        elif x == x2:
            kandinsky.fill_rect(x, min(y, y2), 1, abs(y2 - y) + 1, color)
        else:
            steps = max(abs(x2 - x), abs(y2 - y))
            for k in range(steps + 1):
                px = x + (x2 - x) * k // steps
                py = y + (y2 - y) * k // steps
                kandinsky.set_pixel(px, py, color)

# Menu functions
def draw_menu(title, options, index_selected=0, left_arrow=False):
    """
    Show a menu
    :param title: (str) Title of menu
    :param options: (list) List of menu options
    :param index_selected: (int) Index of the first selected option
    :param left_arrow: (bool) If True, the left arrow key will return -1
    :return: (int) Index of the selected option

    Example usage:
    >>> 
    draw_menu("Menu", [
    {
        "type":"classic",
        "text":"Option"
    },
    {
        "type":"color_picker",
        "value_id":1,
        "text":"Color",
        "value":(200,200,200)
    },
    {
        "type":"cursor",
        "value_id":2,
        "text":"Curseur",
        "value":10,
        "min_value":2,
        "max_value":20,
        "step":2
    }
    ])
    """    
    # Return
    res = "wait"
    values = []
    opts = options

    for option in opts:
        if option["type"] != "classic":
            values.append({"id":option["value_id"],"value":option["value"]})

    # Ion
    left_right_act=0

    # Title
    draw_title(title)

    # Options 
    draw_options(opts, index_selected)

    def set_values():
        for option in opts:
            if option["type"] != "classic":
                for value in values:
                    if value["id"] == option["value_id"]:
                        value["value"] = option["value"]
    def draw_selectcolor(value):
        hues = [
            (0,0,0), (255,0,0), (255,128,0), (255,255,0),
            (0,255,0), (0,255,255), (0,0,255), (75,0,130),
            (128,0,255), (255,0,255), (255,0,128)
        ]
        palette = []
        for x in range(11):
            column = []
            for y in range(5):
                if y == 0:
                    level = x * 25
                    color = (level, level, level)
                else:
                    r, g, b = hues[x]
                    if y == 1:
                        color = (r//2, g//2, b//2)
                    elif y == 2:
                        color = (r, g, b)
                    elif y == 3:
                        color = (r+(255-r)//2, g+(255-g)//2, b+(255-b)//2)
                    else:
                        color = (r+(255-r)*3//4, g+(255-g)*3//4, b+(255-b)*3//4)
                column.append(color)
            palette.append(column)

        cursor_x = 0
        cursor_y = 0
        for x in range(11):
            for y in range(5):
                if palette[x][y] == value:
                    cursor_x = x
                    cursor_y = y

        selected_color = palette[cursor_x][cursor_y]
        end = 1
        while end:
            kandinsky.fill_rect(start_w, start_h + 25, width, 400, (255, 255, 255))
            kandinsky.fill_rect(start_w+20, start_h+35, 15, 15, selected_color)
            kandinsky.draw_string(str(selected_color), start_w+40, start_h+33, (0,0,0))

            # Outline
            draw_line(start_w, start_h, start_w, 400, (184, 184, 184))
            draw_line(start_w + width, start_h, start_w + width, 400, (184, 184, 184))

            for x in range(11):
                for y in range(5):
                    color = palette[x][y]
                    kandinsky.fill_rect(start_w+20+x*20, start_h+50+10+y*20, 15, 15, color)

            cursor_w = start_w+20+cursor_x*20
            cursor_h = start_h+50+10+cursor_y*20
            draw_line(cursor_w-1, cursor_h-1, cursor_w+15, cursor_h-1, (0,0,0))
            draw_line(cursor_w-1, cursor_h+15, cursor_w+15, cursor_h+15, (0,0,0))
            draw_line(cursor_w-1, cursor_h-1, cursor_w-1, cursor_h+15, (0,0,0))
            draw_line(cursor_w+15, cursor_h-1, cursor_w+15, cursor_h+15, (0,0,0))

            if keydown(KEY_LEFT):
                cursor_x -= 1
                if cursor_x < 0:
                    cursor_x = 0
                selected_color = palette[cursor_x][cursor_y]
                time.sleep(ttp)
            if keydown(KEY_RIGHT):
                cursor_x += 1
                if cursor_x >= 11:
                    cursor_x = 10
                selected_color = palette[cursor_x][cursor_y]
                time.sleep(ttp)
            if keydown(KEY_UP):
                cursor_y -= 1
                if cursor_y < 0:
                    cursor_y = 0
                selected_color = palette[cursor_x][cursor_y]
                time.sleep(ttp)
            if keydown(KEY_DOWN):
                cursor_y += 1
                if cursor_y >= 5:
                    cursor_y = 4
                selected_color = palette[cursor_x][cursor_y]
                time.sleep(ttp)
            if keydown(KEY_OK):
                value = selected_color
                end = 0
                time.sleep(ttp)
            if keydown(KEY_BACKSPACE) or keydown(KEY_BACK):
                end = 0
                time.sleep(ttp)

        return value

    selected_value = 0
    while res=="wait":
        opt_type = opts[index_selected].get("type") 
        if opt_type == "cursor" or opt_type == "color_picker":
            left_right_act = 1
        else:
            left_right_act = 0
        if keydown(KEY_DOWN):
            index_selected += 1
            if index_selected >= len(opts):
                index_selected = len(opts) - 1
            draw_options(opts, index_selected)
            time.sleep(ttp)
        if keydown(KEY_UP):
            index_selected -= 1
            if index_selected < 0:
                index_selected = 0 
            draw_options(opts, index_selected)
            time.sleep(ttp)
        if keydown(KEY_RIGHT) or keydown(KEY_OK):
            if left_right_act == 0:
                res = index_selected
                if opts[index_selected].get("value") is not None:
                    selected_value = opts[index_selected]["value"]
            else:
                opt_value = opts[index_selected].get("value")
                if opt_type == "cursor":
                    if opt_value != opts[index_selected]["max_value"]:
                        opts[index_selected]["value"] += opts[index_selected]["step"]
                elif opt_type == "color_picker":
                    opts[index_selected]["value"] = draw_selectcolor(opt_value)
                set_values()
                draw_options(opts, index_selected, key_press="right")
            time.sleep(ttp)
        if keydown(KEY_LEFT):
            if left_arrow and left_right_act == 0:
                res = -1
            elif opt_type == "color_picker" and left_arrow:
                res = -1
            elif opt_type == "cursor":
                opt_value = opts[index_selected].get("value")
                if opt_value != opts[index_selected]["min_value"]:
                    opts[index_selected]["value"] -= opts[index_selected]["step"]
            set_values()
            draw_options(opts, index_selected, key_press="left")
            time.sleep(ttp)
        
        if keydown(KEY_TOOLBOX) or keydown(KEY_BACKSPACE) or keydown(KEY_BACK):
            set_values()
            return [-1, values, selected_value]

    return [res,values,selected_value]

def draw_info(title, message, choices=False, yes_choice="Yes", no_choice="No"):
    """
    Draw a message on the screen
    :param title: (str) Title of the info box
    :param message: (str) Message to display
    :param choices: (bool) Choices to display (True for Yes/No, False for OK)
    :param yes_choice: (str) Text for the Yes button
    :param no_choice: (str) Text for the No button
    """
    kandinsky.fill_rect(start_w, start_h+10, width, 25, (0, 0, 0))
    title_width = len(title) * 10  
    title_x = start_w + (width - title_width) // 2
    kandinsky.draw_string(title, title_x, start_h + 20, (255,255,255), (0, 0, 0))

    kandinsky.fill_rect(start_w, start_h+35, width, 125, (0,0,0))
    lines = []
    words = message.split()
    current_line = ""
    for word in words:
        if len(current_line + " " + word) * 10 <= width - 20:
            current_line += " " + word
        else:
            lines.append(current_line.strip())
            current_line = word
    lines.append(current_line.strip())
    for i in range(len(lines)):
        line = lines[i]
        line_width = len(line) * 10
        line_x = start_w + (width - line_width) // 2
        kandinsky.draw_string(line, line_x, start_h + 50 + i * 20, (255,255,255), (0,0,0))

    def draw_choices(index=0):
        if index == 1:
            yes_color = (0, 177, 180)
            no_color = (255, 255, 255)
        else:
            yes_color = (255, 255, 255)
            no_color = (0, 177, 180)
        # Yes
        kandinsky.fill_rect(start_w + 15, start_h + 125, 110, 22, yes_color)
        yes_choice_width = len(yes_choice) * 10
        yes_choice_x = start_w + 15 + (110 - yes_choice_width) // 2
        kandinsky.draw_string(yes_choice, yes_choice_x, start_h + 127, (0,0,0), yes_color)
        # No
        kandinsky.fill_rect(start_w+140, start_h + 125, 110, 22, no_color)
        no_choice_width = len(no_choice) * 10
        no_choice_x = start_w + 140 + (110 - no_choice_width) // 2
        kandinsky.draw_string(no_choice, no_choice_x, start_h + 127, (0,0,0), no_color)

    if not choices:
        kandinsky.fill_rect(start_w + (width - 80) // 2, start_h + 125, 80, 22, (0, 177, 180))
        kandinsky.draw_string("OK", start_w + (width - 20) // 2, start_h + 127, (0,0,0), (0, 177, 180))
        while True:
            if keydown(KEY_OK) or keydown(KEY_RIGHT) or keydown(KEY_TOOLBOX) or keydown(KEY_BACKSPACE):
                time.sleep(ttp)
                return
    if choices:
        draw_choices()
        index_selected = 0
        while True:
            if keydown(KEY_LEFT):
                index_selected = 1
                draw_choices(index_selected)
                time.sleep(ttp)
            if keydown(KEY_RIGHT):
                index_selected = 0
                draw_choices(index_selected)
                time.sleep(ttp)
            if keydown(KEY_OK):
                time.sleep(ttp)
                return index_selected
            if keydown(KEY_TOOLBOX) or keydown(KEY_BACKSPACE):
                time.sleep(ttp)
                return None

# Components
def draw_title(title):
    """
    Draw title of menu
    :param title: (str) Title of menu
    """
    kandinsky.fill_rect(start_w, start_h, width, 25, (62, 62, 62))
    title_width = len(title) * 10  
    title_x = start_w + (width - title_width) // 2
    kandinsky.draw_string(title, title_x, start_h + 3, (255,255,255), (62, 62, 62))

def draw_options(options, index_selected, key_press=None):
    """
    Draw menu options
    :param options: (list) List of menu options
    :param index_selected: (int) Index of the selected option
    :return: 
    """

    # Draw Options
    visible_count = 4
    visible_start = max(0, min(index_selected - visible_count + 2, len(options) - visible_count))
    visible_options = options[visible_start:visible_start + visible_count]

    frame_height = 400
    kandinsky.fill_rect(start_w, start_h + 25, width, frame_height, (255, 255, 255))

    def draw_cursor(text, value=0, min_value=0, max_value=0, step=0, selected=0):
        if not selected:
            kandinsky.draw_string(text, start_w + 20, opt_start_h + 10, (0, 0, 0), (255, 255, 255))
        else:
            if key_press:
                kandinsky.draw_string(str(value), start_w + 20, opt_start_h + 10, (0, 0, 0), (230, 230, 230))
            else:
                kandinsky.draw_string(text, start_w + 20, opt_start_h + 10, (0, 0, 0), (230, 230, 230))
        draw_line(start_w+125,opt_start_h+20,start_w+width-20,opt_start_h+20,(255,173,131))
        step_count = (max_value - min_value) // step
        value_step = max(0, min(step_count, (value - min_value) // step))
        cursor_x = start_w + 128 + value_step * (width - 148) // step_count
        if ups:
            kandinsky.fill_circle(cursor_x,opt_start_h+21,4,(255, 173, 131))
        else:
            kandinsky.fill_rect(cursor_x,opt_start_h+15,10,10,(255, 173, 131))

    def draw_colorpicker(text, value, selected=0):
        kandinsky.fill_rect(start_w+width-30, opt_start_h+11, 15, 15, value)
        if not selected:
            kandinsky.draw_string(text, start_w + 20, opt_start_h + 10, (0, 0, 0), (255, 255, 255))
        else:
            kandinsky.draw_string(text, start_w + 20, opt_start_h + 10, (0, 0, 0), (230, 230, 230))
        

    for i, option in enumerate(visible_options):
        opt_start_h = start_h + 25 + (i * opt_width)
        if visible_start + i == index_selected:
            kandinsky.fill_rect(start_w, opt_start_h, width, 40, (230, 230, 230))
            if option.get("type") == "classic":
                kandinsky.draw_string(option.get("text"), start_w + 20, opt_start_h + 10, (0, 0, 0), (230, 230, 230))
                if option.get("value") is None:
                    if ups:
                        kandinsky.fill_polygon([(start_w+width-20,opt_start_h+15),(start_w+width-20,opt_start_h+25),(start_w+width-10,opt_start_h+20)],(255,173,131))
                    else:    
                        kandinsky.fill_rect(start_w+width-25,opt_start_h+15,15,15,(255,173,131))
            elif option.get("type") == "cursor":
                draw_cursor(option.get("text"),option.get("value"),option.get("min_value"),option.get("max_value"),option.get("step"), selected=1)
            elif option.get("type") == "color_picker":
                draw_colorpicker(option.get("text"),option.get("value"), selected=1)
        else:
            kandinsky.fill_rect(start_w, opt_start_h, width, 40, (255, 255, 255))
            if option.get("type") == "classic":
                kandinsky.draw_string(option.get("text"), start_w + 20, opt_start_h + 10, (0, 0, 0), (255, 255, 255))
                if option.get("value") is None:
                    if ups:
                        kandinsky.fill_polygon([(start_w+width-20,opt_start_h+15),(start_w+width-20,opt_start_h+25),(start_w+width-10,opt_start_h+20)],(255,173,131))
                    else:
                        kandinsky.fill_rect(start_w+width-25,opt_start_h+15,15,15,(255,173,131))
            elif option.get("type") == "cursor":
                draw_cursor(option.get("text"),option.get("value"),option.get("min_value"),option.get("max_value"),option.get("step"))
            elif option.get("type") == "color_picker":
                draw_colorpicker(option.get("text"),option.get("value"))
        draw_line(
        start_w,
        opt_start_h + opt_width - 1,
        start_w + width,
        opt_start_h + opt_width - 1,
        (184, 184, 184)
        )

    # Outline
    visible_end = len(visible_options)
    draw_line(start_w, start_h, start_w, 400, (184, 184, 184))
    draw_line(start_w + width, start_h, start_w + width, 400, (184, 184, 184))

if ups!=1:
    draw_info("Get Upsilon","Upsilon recommended, other OS are limited with Kandinsky.")
    time.sleep(ttp)