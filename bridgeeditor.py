import moderngl
import numpy as np
import math
import glfw
from PIL import Image, ImageDraw, ImageFont

walls = [[0,50,1,1,True,-6,3,3,3,-3],[20,200,1,-10,False,-6,3,3,3,-3]] #wall format: x_start, x_end, y, z, vertical?, dist, +[dist]*n (signed dist)
girders = []
cuts = []

wall_thickness = 1.27
bridge_length = 1250

snap_threshold = 0.02 #relative to zoom
x_step_small = 5
x_step_large = 100
initial_zoom = 0.01
zoom_rate = 1.2
selection_dist = 0.1

warning_timeout = 2

def init():
    ctx.enable(moderngl.BLEND)
    global basicprog, instanceprog, uiprog, x, camera_center, camera_zoom, mouse_pos_screen, mouse_pos_world, last_mouse_pos, warnings, last_warnings
    global closest_dist_sq, closest_index, closest_pos, dragging_point
    global vertices_buf, circle_buf, circle_vao, rect_buf, rect_vao

    basicprog = ctx.program(
        vertex_shader="""
            #version 330

            in vec2 in_vert;

            void main() {
                gl_Position = vec4(in_vert, 1.0, 1.0);
            }
        """,
        fragment_shader="""
            #version 330

            out vec4 f_color;

            uniform vec4 col;

            void main() {
                f_color = col;
            }
        """,
    )

    instanceprog = ctx.program(
        vertex_shader="""
            #version 330

            in vec2 in_vert;
            in vec2 in_offset;

            uniform float radius;

            void main() {
                gl_Position = vec4(in_vert * radius + in_offset, 1.0, 1.0);
            }
        """,
        fragment_shader="""
            #version 330

            out vec4 f_color;

            uniform vec3 col;

            void main() {
                f_color = vec4(col,1.);
            }
        """,
    )

    uiprog = ctx.program(
        vertex_shader="""
            #version 330

            in vec2 in_vert;
            in vec2 in_uv;
            out vec2 uv;

            void main() {
                uv = in_uv;
                gl_Position = vec4(in_vert, 1.0, 1.0);
            }
        """,
        fragment_shader="""
            #version 330

            in vec2 uv;
            out vec4 f_color;
            uniform sampler2D uitexture;

            void main() {
                f_color = texture(uitexture,uv);
            }
        """,
    )

    #interaction
    x = 0
    camera_center = np.array([0,0],dtype=np.float32)
    camera_zoom = initial_zoom
    mouse_pos_screen = (0,0)
    last_mouse_pos = (0,0)
    mouse_pos_world = np.array([0,0],dtype=np.float32)

    closest_dist_sq = float('inf')
    closest_index = [0,0] #rectangle, point
    closest_pos = [0,0]
    dragging_point = False

    warnings = []
    last_warnings = []

    vertices_buf = ctx.buffer(reserve=1)
    circle_buf = ctx.buffer(reserve=22*8)
    circle_vao = ctx.vertex_array(instanceprog, [(circle_buf, '2f /v','in_vert'),(vertices_buf, '2f /i','in_offset')])

    rect_buf = ctx.buffer(reserve=4*8)
    rect_vao = ctx.vertex_array(basicprog, rect_buf, 'in_vert')

def cleanup_setup():
    ui_texture.release()
    ui_data.release()
    ui_vao.release()
    uisampler.release()

def setup(window):
    global window_size, circle, fntbig, fntsmall, ui_size, ui_texture, ui_vao, axis_scale, ui_redraw
    global ui_data, uisampler

    window_size = glfw.get_window_size(window)

    #circle mesh
    verts = [0,0]
    n = 21 # also change reserve in init
    for i in range(n):
        verts += [math.cos(6.28318530718*i/(n-1)),math.sin(6.28318530718*i/(n-1))*window_size[0]/window_size[1]]

    circleverts = np.array(verts,dtype=np.float32)
    circle_buf.write(circleverts)

    #ui config
    fntbig = ImageFont.truetype("./Roboto-Regular.ttf", .04*window_size[1])
    fntsmall = ImageFont.truetype("./Roboto-Regular.ttf", .02*window_size[1])
    ui_size = (window_size[1]//2,window_size[1]//4)
    ui_pos = (-1,0.5)

    #ui setup
    ui_texture = ctx.texture((int(ui_size[0] * screen_coord_scale[0]), int(ui_size[1] * screen_coord_scale[1])), components=4)
    uisampler = ctx.sampler(filter=(moderngl.NEAREST, moderngl.NEAREST),texture=ui_texture)
    uisampler.use(location=0)
    uiprog['uitexture'] = 0

    ui_scale = (2*ui_size[0]/window_size[0],2*ui_size[1]/window_size[1])
    ui_data = ctx.buffer(np.array([ui_pos[0],ui_pos[1],0,1,
                                        ui_pos[0]+ui_scale[0],ui_pos[1],1,1,
                                        ui_pos[0],ui_pos[1]+ui_scale[1],0,0,
                                        ui_pos[0]+ui_scale[0],ui_pos[1]+ui_scale[1],1,0],
                                        dtype=np.float32).tobytes())
    ui_vao = ctx.vertex_array(uiprog, ui_data, 'in_vert', 'in_uv')

    axis_scale = np.array([1,window_size[0]/window_size[1]],dtype=np.float32)

    ui_redraw = True


def resize(window, width, height):
    ctx.viewport = (0,0,width,height)
    cleanup_setup()
    setup(window)

def render():
    ctx.screen.clear(0.0, 0.0, 0.0, 1.0)

    draw_and_calc_walls()
    draw_and_calc_highlight()
    draw_ui()

def draw_and_calc_walls():
    global active_walls

    active_walls = []
    for wall in walls:
        if x >= wall[0] and x <= wall[1]:
            active_walls.append(True)
        else:
            active_walls.append(False)

    #draw rectangles and collect points
    points_l = []
    for w in range(len(walls)):
        rectangles_i, points_l_i = wall_to_rects_and_points(walls[w])
        if active_walls[w]:
            if walls[w][0] == x: #start color
                basicprog['col'] = (0.5,1,0.5,0.5)
            elif walls[w][1] == x: #end color
                basicprog['col'] = (1,0.5,0.5,0.5)
            else: #generic active color
                basicprog['col'] = (1,1,1,0.5)
            points_l += points_l_i
        else: #inactive color
            basicprog['col'] = (0.5,0.5,1,0.1)

        for rect in rectangles_i:
            data = np.array((([[rect[0],rect[1]],
                                [rect[0]+rect[2],rect[1]],
                                [rect[0],rect[1]+rect[3]],
                                [rect[0]+rect[2],rect[1]+rect[3]]] - camera_center) * camera_zoom * axis_scale).flatten(),dtype=np.float32).tobytes()
            rect_buf.write(data)
            rect_vao.render(moderngl.TRIANGLE_STRIP)

    if True in active_walls:
        #draw points
        instanceprog['col'] = (1,1,1)
        instanceprog['radius'] = 0.005
        #points_l = []
        #for rect in rectangles:
        #    points_l += [[rect[0],rect[1]],[rect[0]+rect[2],rect[1]],[rect[0],rect[1]+rect[3]],[rect[0]+rect[2],rect[1]+rect[3]]]
        points = (np.array(points_l,dtype=np.float32) - camera_center) * camera_zoom * axis_scale
        num_points = points.shape[0]
        vertices_buf.orphan(8*len(points))
        vertices_buf.write(points.flatten())
        circle_vao.render(moderngl.TRIANGLE_FAN,instances=num_points)

def draw_and_calc_highlight():
    global closest_dist_sq, closest_index, closest_pos

    if not dragging_point:
        closest_dist_sq = float('inf')
        closest_index = [0,0] #rectangle, point
        closest_pos = [0,0]
        for w in range(len(walls)):
            if active_walls[w]:
                points = wall_to_points(walls[w])
                for i in range(len(points)):
                    dist_sq = (mouse_pos_world[0] - points[i][0])**2 + (mouse_pos_world[1] - points[i][1])**2
                    if dist_sq < closest_dist_sq:
                        closest_dist_sq = dist_sq
                        closest_index = [w, i]
                        closest_pos = points[i]
    if closest_dist_sq ** 0.5 * camera_zoom < selection_dist:
        if not dragging_point:
            instanceprog['col'] = (1,0.3,0.1)
            instanceprog['radius'] = 0.007
        else:
            instanceprog['col'] = (1,0,0)
            instanceprog['radius'] = 0.009
        points = (np.array(closest_pos,dtype=np.float32) - camera_center) * camera_zoom * axis_scale
        vertices_buf.orphan(8)
        vertices_buf.write(points)
        circle_vao.render(moderngl.TRIANGLE_FAN,instances=1)

def draw_ui():
    global ui_redraw, last_warnings

    for warning in warnings:
        if warning[1] + warning_timeout < glfw.get_time():
            warnings.remove(warning)
    if warnings != last_warnings:
        ui_redraw = True
    last_warnings = warnings.copy()

    if ui_redraw:
        ui_redraw = False
        ui = Image.new("RGBA", (int(ui_size[0] * screen_coord_scale[0]), int(ui_size[1] * screen_coord_scale[1])), (255, 255, 255, 0))
        d = ImageDraw.Draw(ui)

        #info
        d.text((.01*window_size[1], .01*window_size[1]), f"x={x}", font=fntbig, fill=(255, 255, 255, 255))
        d.text((.15*window_size[1], .018*window_size[1]), "(up/down arrows, ±shift)", font=fntsmall, fill=(255, 255, 255, 255))
        d.text((.01*window_size[1], .06*window_size[1]), "Add Objects:\n  v: vertical wall\n  h: horizontal wall\n  g: girder\n  c: cut\nHighlighted Element:\n  d: delete element\n  f: add fold\n  ,/.±shift: move in x", font=fntsmall, fill=(255, 255, 255, 255))

        #keyframes
        active_frames = [50,20,600,1250,1200,1100,1205,1005,1025,956,250,670,980,50,20,600,1250,1200,1100,1205,1005,1025,956,250,670,980]
        d.text((.21*window_size[1], .06*window_size[1]), split_text_list("keyframes: ", active_frames, 29), font=fntsmall, fill=(255, 255, 255, 255))

        #warnings
        warnings_txt = []
        for warning in warnings:
            warnings_txt.append(warning[0])
        d.text((.01*window_size[1], .28*window_size[1]), split_text_list("",warnings_txt,80), font=fntsmall, fill=(255, 0, 0, 255))

        ui_texture.write(ui.tobytes())
    ui_vao.render(moderngl.TRIANGLE_STRIP)

def refresh_keyframes():
    print("TODO: refresh_keyframes")

def split_text_list(initial_text,textlist,max_len):
    cur_txt = initial_text
    line_len = len(initial_text)
    for f in sorted(textlist):
        if line_len + len(str(f)) > max_len:
            line_len = 0
            cur_txt += "\n"
        cur_txt += str(f) + ", "
        line_len += len(str(f))
    return cur_txt[:-2]

def on_key_event(window, key, scancode, action, modifiers):
    global ui_redraw, x

    if (action == glfw.PRESS) or (action == glfw.REPEAT):
        if key == glfw.KEY_UP:
            ui_redraw = True
            if glfw.get_key(window, glfw.KEY_LEFT_SHIFT) or glfw.get_key(window, glfw.KEY_RIGHT_SHIFT):
                x += x_step_large
            else:
                x += x_step_small
        if key == glfw.KEY_DOWN:
            ui_redraw = True
            if glfw.get_key(window, glfw.KEY_LEFT_SHIFT) or glfw.get_key(window, glfw.KEY_RIGHT_SHIFT):
                x -= x_step_large
            else:
                x -= x_step_small
        x = min(max(x,0),bridge_length)

    if action == glfw.PRESS:
        if key == glfw.KEY_V: #vetical line
            walls.append([x, min(x + 2 * x_step_large, bridge_length), mouse_pos_world[0], mouse_pos_world[1],True,8*wall_thickness])
            refresh_keyframes()
        if key == glfw.KEY_H: #horizontal line
            walls.append([x, min(x + 2 * x_step_large, bridge_length), mouse_pos_world[0], mouse_pos_world[1],False,8*wall_thickness])
            refresh_keyframes()
        if key == glfw.KEY_F:
            add_fold_control()
        if key == glfw.KEY_COMMA:
            push_object_control(window, -1)
        if key == glfw.KEY_PERIOD:
            push_object_control(window, 1)

def add_fold_control():
    if closest_dist_sq ** 0.5 * camera_zoom < selection_dist:
        if closest_index[1] + 5 == len(walls[closest_index[0]]):
            walls[closest_index[0]].append(8*wall_thickness)
        elif closest_index[1] == 0:
            walls[closest_index[0]].insert(5,-8*wall_thickness)
            if walls[closest_index[0]][4]: #if vertical
                walls[closest_index[0]][2] += 8*wall_thickness
            else:
                walls[closest_index[0]][3] += 8*wall_thickness
            walls[closest_index[0]][4] = not walls[closest_index[0]][4]
        else:
            warn("no end highlighted")
    else:
        warn("no end highlighted")

def push_object_control(window, direction):
    if closest_dist_sq ** 0.5 * camera_zoom < selection_dist:
        step_size = x_step_large if (glfw.get_key(window, glfw.KEY_LEFT_SHIFT) or glfw.get_key(window, glfw.KEY_RIGHT_SHIFT)) else x_step_small
        if walls[closest_index[0]][0] == x:
            walls[closest_index[0]][0] = min(max(walls[closest_index[0]][0] + step_size * direction, 0), walls[closest_index[0]][1] - x_step_small)
        elif walls[closest_index[0]][1] == x:
            walls[closest_index[0]][1] = min(max(walls[closest_index[0]][1] + step_size * direction, walls[closest_index[0]][0] + x_step_small), bridge_length)
        else:
            warn("not at start or end of object")
    else:
        warn("no object highlighted")

def on_mouse_scroll_event(window, x_offset: float, y_offset: float):
    global camera_zoom, camera_center, mouse_pos_world
    camera_zoom *= zoom_rate ** y_offset
    camera_center = zoom_rate ** -y_offset * (camera_center - mouse_pos_world) + mouse_pos_world
    mouse_pos_world = screen_to_world(mouse_pos_screen)

def on_mouse_position_event(window, x, y):
    global mouse_pos_screen, mouse_pos_world, camera_center, last_mouse_pos, dragging_point, closest_pos, point_offset_from_mouse, mouse_original, wall_original
    mouse_pos_screen = (x,y)
    mouse_pos_world = screen_to_world(mouse_pos_screen)

    #mouse pan
    if (glfw.get_mouse_button(window, glfw.MOUSE_BUTTON_LEFT) and (glfw.get_key(window, glfw.KEY_LEFT_SHIFT) or glfw.get_key(window, glfw.KEY_RIGHT_SHIFT))) or glfw.get_mouse_button(window, glfw.MOUSE_BUTTON_MIDDLE):
        camera_center -= 2 * np.array([x - last_mouse_pos[0],last_mouse_pos[1]-y],dtype=np.float32) / (camera_zoom * window_size[0])
    # mouse drag
    elif glfw.get_mouse_button(window, glfw.MOUSE_BUTTON_LEFT):
        if closest_dist_sq ** 0.5 * camera_zoom < selection_dist:
            dragging_point = True

            #runs at start of drag action
            if not point_offset_from_mouse:
                wall = walls[closest_index[0]]
                point_offset_from_mouse = [closest_pos[0] - mouse_pos_world[0], closest_pos[1] - mouse_pos_world[1]]
                mouse_original = mouse_pos_world.copy()
                wall_original = wall.copy()

            closest_pos = [point_offset_from_mouse[0] + mouse_pos_world[0], point_offset_from_mouse[1] + mouse_pos_world[1]] #just used as the visual point indicator
            mouse_offset = [mouse_pos_world[0] - mouse_original[0], mouse_pos_world[1] - mouse_original[1]]

            mouse_offset, closest_pos = snapping(mouse_offset, closest_pos)

            wall = wall_original.copy()
            wall = move_wall(wall, mouse_offset)
            walls[closest_index[0]] = wall
    else:
        dragging_point = False
        point_offset_from_mouse = None
        mouse_original = None
        wall_original=None
    last_mouse_pos = mouse_pos_screen

def move_wall(wall, mouse_offset):
    #move to position
    vh = (int(wall[4]) + closest_index[1]) % 2 == 0 #is it on a vertical->horizontal transition?
    i = closest_index[1] + 5

    if i >= 7:
        wall[i - 2] += mouse_offset[int(not vh)]
    else:
        if vh:
            wall[2] += mouse_offset[0]
        else:
            wall[3] += mouse_offset[1]
    if i < len(wall):
        wall[i] -= mouse_offset[int(not vh)]
    if i >= 6:
        wall[i - 1] += mouse_offset[int(vh)]
    else:
        if vh:
            wall[3] += mouse_offset[1]
        else:
            wall[2] += mouse_offset[0]
    if i < len(wall) - 1:
        wall[i + 1] -= mouse_offset[int(vh)]

    return wall

def snapping(mouse_offset, closest_pos):
    #get rectangles for snapping
    rectangles = []
    for w in range(len(walls)):
        if active_walls[w]:
            rects_i, _ = wall_to_rects_and_points(walls[w])
            if w == closest_index[0]:
                rects_i = rects_i[:max(closest_index[1]-2,0)] + rects_i[closest_index[1]+2:]
            rectangles += rects_i

    snap_x, snap_y = snapping_offset(rectangles, closest_pos)
    if snap_x > 0:
        snap_x -= wall_thickness*0.5
    else:
        snap_x += wall_thickness*0.5
    if snap_y > 0:
        snap_y -= wall_thickness*0.5
    else:
        snap_y += wall_thickness*0.5

    if abs(snap_x) < snap_threshold/camera_zoom:
        mouse_offset[0] -= snap_x
        closest_pos[0] -= snap_x
    if abs(snap_y) < snap_threshold/camera_zoom:
        mouse_offset[1] -= snap_y
        closest_pos[1] -= snap_y

    return mouse_offset, closest_pos

def on_mouse_button_event(window, button, action, modifiers):
    global dragging_point
    if action == glfw.PRESS:
        if ((button == glfw.MOUSE_BUTTON_LEFT) and (closest_dist_sq ** 0.5 * camera_zoom < selection_dist)) and not (glfw.get_key(window, glfw.KEY_LEFT_SHIFT) or glfw.get_key(window, glfw.KEY_RIGHT_SHIFT)):
            dragging_point = True
    elif action == glfw.RELEASE:
        if button == glfw.MOUSE_BUTTON_LEFT:
            dragging_point = False

def screen_to_world(p):
    return np.array([(p[0]/window_size[0] - 0.5)*2,-(p[1]/window_size[1] - 0.5)*2],dtype=np.float32) / axis_scale / camera_zoom + camera_center

def snapping_offset(rects, origin):
    closest_hit_dist_h = float('inf')
    closest_hit_offset_h = float('inf')
    closest_hit_dist_v = float('inf')
    closest_hit_offset_v = float('inf')
    for rect in rects:
        points = [[rect[0],rect[1]],
            [rect[0]+rect[2],rect[1]],
            [rect[0],rect[1]+rect[3]],
            [rect[0]+rect[2],rect[1]+rect[3]]]
        #vertical
        if (points[0][0] < origin[0]) and (points[1][0] > origin[0]):
            offset = origin[1] - points[0][1]
            if abs(offset) < closest_hit_dist_v:
                closest_hit_dist_v = abs(offset)
                closest_hit_offset_v = offset
            offset = origin[1] - points[2][1]
            if abs(offset) < closest_hit_dist_v:
                closest_hit_dist_v = abs(offset)
                closest_hit_offset_v = offset
        #horizontal
        if (points[0][1] < origin[1]) and (points[2][1] > origin[1]):
            offset = origin[0] - points[0][0]
            if abs(offset) < closest_hit_dist_h:
                closest_hit_dist_h = abs(offset)
                closest_hit_offset_h = offset
            offset = origin[0] - points[1][0]
            if abs(offset) < closest_hit_dist_h:
                closest_hit_dist_h = abs(offset)
                closest_hit_offset_h = offset
    return closest_hit_offset_h, closest_hit_offset_v

def segment_to_rect(y, z, vertical, dist, first):
    if first:
        if vertical:
            if dist > 0:
                return [y - wall_thickness*0.5, z - wall_thickness*0.5 , wall_thickness, dist + wall_thickness]
            else:
                return [y - wall_thickness*0.5, z + dist - wall_thickness*0.5, wall_thickness, -dist + wall_thickness]
        else:
            if dist > 0:
                return [y - wall_thickness*0.5, z-wall_thickness*0.5, dist + wall_thickness, wall_thickness]
            else:
                return [y + dist - wall_thickness*0.5, z-wall_thickness*0.5, -dist + wall_thickness, wall_thickness]
    else:
        if vertical:
            if dist > 0:
                return [y - wall_thickness*0.5, z + wall_thickness*0.5 , wall_thickness, dist]
            else:
                return [y - wall_thickness*0.5, z + dist - wall_thickness*0.5, wall_thickness, -dist]
        else:
            if dist > 0:
                return [y + wall_thickness*0.5, z-wall_thickness*0.5, dist, wall_thickness]
            else:
                return [y + dist - wall_thickness*0.5, z-wall_thickness*0.5, -dist, wall_thickness]

#wall format: x_start, x_end, y, z, vertical?, dist, +[dist]*n (signed dist)
def wall_to_rects_and_points(wall):
    points = []
    rects = []
    x_start, x_end, y, z, vertical = wall[0:5]
    for i in range(5, len(wall)):
        points.append([y,z])
        rects.append(segment_to_rect(y, z, vertical, wall[i], i == 5))
        if vertical:
            z += wall[i]
        else:
            y += wall[i]
        vertical = not vertical
    points.append([y,z])
    return rects, points

def wall_to_points(wall):
    points = []
    x_start, x_end, y, z, vertical = wall[0:5]
    for i in range(5, len(wall)):
        points.append([y,z])
        if vertical:
            z += wall[i]
        else:
            y += wall[i]
        vertical = not vertical
    points.append([y,z])
    return points

def warn(message):
    warnings.append([message, glfw.get_time()])

def main():
    global ctx, screen_coord_scale

    # Create a windowed mode window and its OpenGL context
    glfw.init()
    glfw.window_hint(glfw.SAMPLES,4)
    glfw.window_hint(glfw.RESIZABLE,True)
    window = glfw.create_window(1280, 720, "Bridge Editor", None, None)

    screen_coord_scale = glfw.get_window_content_scale(window)

    # Make the window's context current
    glfw.make_context_current(window)

    ctx = moderngl.create_context()
    ctx.viewport = (0,0) + glfw.get_framebuffer_size(window)
    init()
    setup(window)

    glfw.set_framebuffer_size_callback(window, resize)
    glfw.set_key_callback(window, on_key_event)
    glfw.set_cursor_pos_callback(window, on_mouse_position_event)
    glfw.set_scroll_callback(window, on_mouse_scroll_event)
    glfw.set_mouse_button_callback(window, on_mouse_button_event)

    # Loop until the user closes the window
    while not glfw.window_should_close(window):
        # Render here, e.g. using pyOpenGL
        render()

        # Swap front and back buffers
        glfw.swap_buffers(window)

        # Poll for and process events
        glfw.poll_events()

    glfw.terminate()

if __name__ == "__main__":
    main()
