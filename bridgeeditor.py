import moderngl
import numpy as np
import math
import glfw
from PIL import Image, ImageDraw, ImageFont

#Optimized design
#walls = [[0.0, 1010.0389592090437, -55.585801854221835, 61.407822965078566, False, 103.76318037914197], [235.299430404732, 1249.5356956648266, -58.05979143364189, 60.13843782170994, False, 22.577142324032817, -117.45814687163084, 63.46060371085371, 117.45720945412182, 24.718985704192377], [23.454847887741487, 54.845079854845835, -29.752632327017718, 60.13787946259679, False, 47.68666987802506], [23.45486279879298, 54.84434265640772, -29.752632327017718, -56.05078035167404, False, 49.27943217987161], [23.45486426100409, 54.84113700090987, -34.21268725893055, 5.851785044826095, True, 54.38204542636896], [23.454820000085775, 54.83977117478034, 26.708317367820687, 1.3437852508916208, True, 58.87723050004113], [224.8863377263765, 499.43753510414984, -30.687676500010475, 60.138176764050705, False, 48.9158214675937], [224.39551298484616, 249.7028515693131, -30.105946043398976, -56.05047142325786, False, 49.45041921712503], [224.3941654430251, 249.70365334301619, -34.21268231761588, 5.8517822578723, True, 54.382048267133904], [224.39415281684364, 249.7037597909781, 26.70821405478328, 3.105463229539531, True, 57.13097045143416], [499.38027823350745, 748.5122986932465, 22.419483184814453, 60.13841674426582, False, -51.358746767977465], [720.0, 748.5122986932465, 26.70804216211854, -45.728835267823996, True, 99.48529252506445], [1000.2994267923668, 1026.2469459200397, 26.708014937740796, -2.165266708334723, True, 62.36546202641409], [1000.2994263348455, 1026.2469310335073, -34.212702759307085, 3.9143168281173004, True, 56.32149336593749], [1000.2994254955183, 1026.2470667281088, -31.066759930699565, -56.04994331181364, False, 52.41761332284119], [748.4240317092925, 1026.2472942354782, -32.82205581665039, 60.13815426716035, False, 53.70204162597656], [1200.2994268609655, 1225.3235081655398, 26.707986533462368, -4.120706648796384, True, 64.29014829027915], [1200.2994268609655, 1225.3235121783107, -34.212721529338246, -4.120706648796384, True, 64.29014829027915], [1200.2994251577093, 1225.3235094674785, -30.074397584938716, -56.04966425414429, False, 49.48758552940139], [1200.299425043545, 1225.3234933930885, -30.672528197428157, 60.13836345254326, False, 48.74524592174399], [1009.9968274926982, 1250.0, -54.201945007056196, 61.408363452543256, False, 104.16083806361911], [211.9034624163669, 248.93826640897316, -40.467544581835305, 58.86848201480716, False, 3.7148493680982146, -117.45878142278426, 66.00083634385733, 117.45796109261686, 1.2117499710374826], [0.2994304047261631, 235.299430404732, -43.16809875424343, 60.13848201480715, False, 7.685403540506339, -117.45878142278426, 63.46083634385732, 117.45796109261686, 12.038409253294162], [499.3802782657565, 525.0, -34.212682194540385, -38.5723981717104, True, 96.49415288574993], [499.38027829800546, 525.0, -26.855751037597656, -56.05004907240801, False, 44.13349914550781], [499.38027833025444, 525.0, 26.707954601244634, -47.11217639537685, True, 105.38031929012502], [720.0, 748.5122986932465, -34.21264910960908, -33.87864666453579, True, 80.55128608068387], [720.0, 748.5122986932465, -20.241880416870117, -56.0497090499209, False, 28.211912155151367]]
#diaphragms = [[27.74942883664977, -33.72681427001953, -51.73213348404367, 114.94278179467568, 60.52082824707031], [218.98494406389375, -33.726810455322266, -51.719167113481625, 114.93598389166257, 60.54398727416992], [499.38027829156533, -33.57767625407093, -55.41587601912914, 114.92000188228621, 59.650728463362114], [748.5122986932465, -33.577675973016504, -55.41586834599175, 114.91998998893271, 59.650728825950786], [1025.7968647002372, -33.726722717285156, -51.75112717602027, 114.96744803535066, 60.475223541259766], [1215.037390872858, -33.726863861083984, -51.718716971755725, 114.93609070495347, 60.48772430419922]]

#Final design
walls = [[0.0, 1010, -55.585801854221835, 61.407822965078566, False, 103.76318037914197], [235.0, 1250, -58.05979143364189, 60.13843782170994, False, 22.577142324032817, -117.45814687163084, 63.46060371085371, 117.45720945412182, 24.718985704192377], [25, 50, -32.94269561767578, 60.13782501220703, False, 58.381011962890625], [25, 50, -32.94269561767578, -56.05030059814453, False, 58.380836486816406], [25, 50, -34.21269607543945, -56.05030059814453, True, 116.18812561035156], [25, 50, 26.708141326904297, -56.0503044128418, True, 116.18812561035156], [225, 500, -32.94269561767578, 60.13782501220703, False, 58.380836486816406], [225, 250, -32.94269561767578, -56.05030059814453, False, 58.380836486816406], [225, 250, -34.212650299072266, -56.05030059814453, True, 116.18812561035156], [225, 250, 26.70814323425293, -56.050296783447266, True, 116.18811798095703], [500, 750, 25.438051223754883, 60.13912582397461, False, -58.38072204589844], [725.0, 750, 26.70795440673828, -56.049705505371094, True, 116.1875228881836], [1000.0, 1025, 26.707956314086914, -56.049705505371094, True, 116.18807220458984], [1000.0, 1025, -34.212650299072266, -56.04970932006836, True, 116.18807220458984], [1000.0, 1025, -32.94264602661133, -56.04970932006836, False, 58.38059997558594], [750, 1025, -32.94170379638672, 60.13836669921875, False, 58.37965774536133], [1200.0, 1225.0, 26.70795440673828, -56.049705505371094, True, 116.18807220458984], [1200.0, 1225.0, -34.212650299072266, -56.049713134765625, True, 116.18807983398438], [1200.0, 1225.0, -32.942649841308594, -56.04970932006836, False, 58.3806037902832], [1200.0, 1225.0, -32.94264602661133, 60.13836669921875, False, 58.38059997558594], [1010, 1250.0, -54.201945007056196, 61.408363452543256, False, 104.16083806361911], [210, 260, -40.467544581835305, 58.86848201480716, False, 3.7148493680982146, -117.45878142278426, 66.00083634385733, 117.45796109261686, 1.2117499710374826], [0, 235, -43.16809875424343, 60.13848201480715, False, 7.685403540506339, -117.45878142278426, 63.46083634385732, 117.45796109261686, 12.038409253294162], [500, 525.0, -34.21267318725586, -56.049705505371094, True, 116.18753814697266], [500, 525.0, -32.94267272949219, -56.04970932006836, False, 58.38072204589844], [500, 525.0, 26.708051681518555, -56.049705505371094, True, 116.18753051757812], [725.0, 750, -34.212650299072266, -56.049705505371094, True, 116.18753051757812], [725.0, 750, -32.942649841308594, -56.04970932006836, False, 58.3806037902832]]
diaphragms = [[25, -33.57769775390625, -55.41530227661133, 114.91812133789062, 59.650840759277344], [225, -33.57765197753906, -55.41530227661133, 114.91812896728516, 59.650794982910156], [500, -33.57767625407093, -55.41587601912914, 114.92000188228621, 59.650728463362114], [750, -33.577675973016504, -55.41586834599175, 114.91998998893271, 59.650728825950786], [1025.0, -33.57765197753906, -55.414710998535156, 114.91807556152344, 59.65060806274414], [1225.0, -33.57765197753906, -55.414710998535156, 114.91807556152344, 59.650604248046875]]

# Design 0
# walls = [[0, 1250, 16.27, 1.27, False, -100], [0, 1250, 0, 0, False, 5.635, -73.73, -78.73, 73.73, 5.635]]
# diaphragms = [[12.5, -72.45999908447266, -73.09500122070312, 72.46000671386719, 77.46000671386719], [37.5, -72.45999145507812, -73.09500885009766, 72.46000671386719, 77.45999145507812], [412.5, -72.45999908447266, -73.09500122070312, 72.45999908447266, 77.45999908447266], [812.5, -72.45999908447266, -73.09500122070312, 72.45999908447266, 77.45999908447266], [1212.5, -72.45999908447266, -73.09500122070312, 72.45999908447266, 77.45999908447266], [1237.5, -72.45999908447266, -73.09500122070312, 72.45999908447266, 77.45999908447266]]

#using the technique where the derivatives adjust an unquantized version but strength is calculated from the quantization (known as quantization aware training)
unquantized_walls = walls

#update before solving!!
deck_surfaces = [[0,0],[20,0]]

#removing wall diaphragm joins for now since I think the solver assumes that anything that isn't glued is firmly joined
#wall_diaphragm_joins = [[2, 1, 0, 1, 0.0, 1225, -19.771860122680664, 21.387359619140625, 9.680276870727539, 21.387359619140625], [4, 1, 0, 0, 1.0, 1225, -20.089359283447266, 4.839808464050293, -20.089359283447266, 20.43485450744629], [5, 1, 0, 2, 1.0, 1225, 9.997776985168457, 4.839808464050293, 9.997776985168457, 20.434852600097656], [3, 1, 0, 3, 0.0, 1225, -19.771860122680664, 3.887308359146118, 9.680276870727539, 3.887308359146118], [6, 0, 0, 1, 0.0, 25, -19.136859893798828, 21.387351989746094, 9.045276641845703, 21.387351989746094], [7, 0, 0, 3, 0.0, 25, -19.136859893798828, 3.887308359146118, 9.045276641845703, 3.887308359146118], [8, 0, 0, 0, 1.0, 25, -20.089359283447266, 4.204808235168457, -20.089359283447266, 21.06985092163086], [9, 0, 0, 2, 1.0, 25, 9.997776985168457, 4.204808235168457, 9.997776985168457, 21.06985092163086]]

#wall format: x_start, x_end (not inclusive), y, z, vertical?, dist, +[dist]*n (signed dist)
#note: maybe should add support for glue between diaphragms?

#diaphragm format: x, y, z, dist, +[dist]*n (signed dist). Always starts vertical.

#join format: [wall index, diaphragm index, wall_line_index, diaphragm_line_index, Vertical?, x, y1, z1, y2, z2]
#location params are used to check for rendering, they're recalculated on movement

#bridge params
wall_thickness = 1.27
bridge_length = 1250
deck_width = 100
max_wall_length = 1016
max_wall_width = 813
max_paper_area = 1016*813*0.825 #want paper left over to be able to fit in shapes, make repairs/redo parts, etc
max_height = 200
rounded_height_increment = 20
height_snap_margin = 2 #how far past the halfway point between two rounded heights the solver has to get before the height changes
support_x_1 = 25
support_x_2 = 1225

#editor config
tolerance = 0.1 #for various solver parameters, such as glue distance threshold
glue_render_thickness = 0.4
snap_threshold = 0.02 #relative to zoom
x_step_small = 5
x_step_large = 100
initial_zoom = 0.01
zoom_rate = 1.2
selection_dist = 0.1
camera3d_speed_vertical = 3.
camera3d_speed_horizontal = 3.
camera3d_speed_slow = 50
camera3d_speed_fast = 300
warning_timeout = 2
mirror_along_x = False

#solver state. Defined here as well as in init() because the solver's worker processes import this file without ever opening the editor window
all_glue_before = None
solver_diaphragm_joins = None
prev_quantized_height = None

initialized = False
def init():
    global basicprog, instanceprog, uiprog, x, camera_center, camera_zoom, mouse_pos_screen, mouse_pos_world, last_mouse_pos, warnings, last_warnings, editmode, active_frames
    global closest_dist_sq, closest_index, closest_pos, closest_type, closest_join, closest_wall_line, dragging_point
    global vertices_buf, circle_buf, circle_vao, rect_buf, rect_vao
    global point_offset_from_mouse, mouse_original, object_original
    global prog3d, bridge_buf_updated, prog3d_data_buf, prog3d_index_buf, prog3d_vao, camera3d_v, camera3d_h, camera3d_pos, camera3d_forward, camera3d_up, camera3d_right, last_time
    global all_glue_before, solver_diaphragm_joins, prev_quantized_height

    ctx.enable(moderngl.BLEND)
    ctx.disable(moderngl.CULL_FACE)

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

    prog3d = ctx.program(
        vertex_shader="""
            #version 330

            #define fov 1.
            #define near 0.1
            #define far 100000

            in vec3 in_vert;
            uniform vec3 forward;
            uniform vec3 up;
            uniform vec3 right;
            uniform vec3 pos;
            uniform float sy_sx;

            void main() {
                //https://learnopengl.com/Getting-started/Camera
                mat4x4 lookAt = mat4x4(vec4(right.x,up.x,forward.x,0),
                                vec4(right.y,up.y,forward.y,0),
                                vec4(right.z,up.z,forward.z,0),
                                vec4(-pos.x*right.x-pos.y*right.y-pos.z*right.z,-pos.x*up.x-pos.y*up.y-pos.z*up.z,-pos.x*forward.x-pos.y*forward.y-pos.z*forward.z,1));

                //https://www.songho.ca/opengl/gl_projectionmatrix.html
                //width = fov * near
                //height = fov * near * screen_height/screen_width
                mat4x4 project = mat4x4(vec4(1./fov, 0, 0, 0),
                                vec4(0, 1./(sy_sx*fov), 0, 0),
                                vec4(0, 0, -(far + near) / (far - near), -1),
                                vec4(0, 0, -2 * far * near / (far - near), 0));

                gl_Position = project * lookAt * vec4(in_vert, 1.);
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
    closest_type = ""
    closest_join = [None, 0]
    dragging_point = False
    closest_wall_line = [None, None]

    warnings = []
    last_warnings = []

    vertices_buf = ctx.buffer(reserve=1)
    circle_buf = ctx.buffer(reserve=22*8)
    circle_vao = ctx.vertex_array(instanceprog, [(circle_buf, '2f /v','in_vert'),(vertices_buf, '2f /i','in_offset')])

    rect_buf = ctx.buffer(reserve=4*8)
    rect_vao = ctx.vertex_array(basicprog, rect_buf, 'in_vert')

    prog3d_data_buf = ctx.buffer(reserve=36)
    prog3d_index_buf = ctx.buffer(reserve=12)
    prog3d_vao = ctx.vertex_array(prog3d, prog3d_data_buf, 'in_vert', index_buffer = prog3d_index_buf)

    camera3d_v = 0
    camera3d_h = 0
    camera3d_forward, camera3d_up, camera3d_right = [0,0,-1], [0,1,0], [1,0,0]

    camera3d_pos = [0, 0, -100]
    last_time = 0

    editmode = True
    bridge_buf_updated = False

    #drag state, set when a drag starts
    point_offset_from_mouse = None
    mouse_original = None
    object_original = None

    all_glue_before = None
    solver_diaphragm_joins = None
    prev_quantized_height = None

    active_frames = []
    refresh_keyframes()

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
    ui_size = (window_size[1]//1.5,window_size[1]//3)
    ui_pos = (-1,1/3)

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
    #a minimised window reports a size of 0x0: there is nothing to draw, and setup() divides by the height
    if width == 0 or height == 0 or 0 in glfw.get_window_size(window):
        return
    ctx.viewport = (0,0,width,height)
    cleanup_setup()
    setup(window)

def render(window):
    global bridge_buf_updated

    ctx.screen.clear(0.0, 0.0, 0.0, 1.0)

    if editmode:
        bridge_buf_updated = False
        if mirror_along_x:
            mirror(walls, diaphragms)
        #solve_join_constraints()
        draw_and_calc_walls()
        draw_and_calc_diaphragms()
        draw_and_calc_selection()
        draw_ui()
    else:
        camera_movement(window)
        if not bridge_buf_updated:
            write_bridge_3d()
            bridge_buf_updated = True
        render_bridge_3d()
        draw_ui_3d()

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

    draw_and_calc_glue()
    #draw_wall_diaphragm_joins()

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

def draw_and_calc_diaphragms():
    global active_diaphragms

    active_diaphragms = []
    for diaphragm in diaphragms:
        if x == diaphragm[0]:
            active_diaphragms.append(True)
        else:
            active_diaphragms.append(False)

    #draw rectangles and collect points
    points_l = []
    for d in range(len(diaphragms)):
        rectangles_i, points_l_i = diaphragm_to_rects_and_points(diaphragms[d])
        if active_diaphragms[d]:
            basicprog['col'] = (1,1,1,0.5)
            points_l += points_l_i
        else: #inactive color
            basicprog['col'] = (0.5,0.5,1,0.05)

        for rect in rectangles_i:
            data = np.array((([[rect[0],rect[1]],
                                [rect[0]+rect[2],rect[1]],
                                [rect[0],rect[1]+rect[3]],
                                [rect[0]+rect[2],rect[1]+rect[3]]] - camera_center) * camera_zoom * axis_scale).flatten(),dtype=np.float32).tobytes()
            rect_buf.write(data)
            rect_vao.render(moderngl.TRIANGLE_STRIP)

    if True in active_diaphragms:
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

#join format: [wall index, diaphragm index, wall_line_index, diaphragm_line_index, Vertical?, x, y1, z1, y2, z2]
def draw_wall_diaphragm_joins():
    for j in range(len(wall_diaphragm_joins)):
        join = wall_diaphragm_joins[j]
        if join[5] == x:
            if closest_join[0] == j and closest_join[1] ** 0.5 * camera_zoom < selection_dist:
                basicprog['col'] = (1,0.3,0.1,1)
            else:
                basicprog['col'] = (1,0.3,0.1,0.6)
            axis = int(join[4])
            points = [[join[6+axis],join[7-axis] - glue_render_thickness],
                                [join[8+axis],join[7-axis] - glue_render_thickness],
                                [join[6+axis],join[7-axis] + glue_render_thickness],
                                [join[8+axis],join[7-axis] + glue_render_thickness]]
            if axis:
                points = np.flip(points, axis=1)
            data = np.array(((points - camera_center) * camera_zoom * axis_scale).flatten(),dtype=np.float32).tobytes()
            rect_buf.write(data)
            rect_vao.render(moderngl.TRIANGLE_STRIP)

def draw_and_calc_glue():
    calc_glue(active_walls, x)

    #glue format: y, z, vertical?, dist, wall 1 id, wall 2 id, line 1 index, line 2 index
    for gl in glue:
        basicprog['col'] = (0.1,0.2,1,0.6)
        axis = int(gl[2])
        points = [[gl[axis],gl[1-axis] - glue_render_thickness],
                            [gl[axis]+gl[3],gl[1-axis] - glue_render_thickness],
                            [gl[axis],gl[1-axis] + glue_render_thickness],
                            [gl[axis]+gl[3],gl[1-axis] + glue_render_thickness]]
        if gl[2]:
            points = np.flip(points, axis=1)

        data = np.array(((points - camera_center) * camera_zoom * axis_scale).flatten(),dtype=np.float32).tobytes()
        rect_buf.write(data)
        rect_vao.render(moderngl.TRIANGLE_STRIP)

#line format: vertical?, y_lower, z_lower, y_higher, z_higher
def draw_and_calc_selection():
    global ui_redraw, closest_wall_line
    if not dragging_point:
        calc_selection()
        # wall_line, diaphragm_line = calc_potential_joins(active_walls, x)
        # if wall_line:
        #     if wall_line[0]: #show only segment with both lines
        #         line = [True, (wall_line[1] + diaphragm_line[1])*0.5, max(wall_line[2], diaphragm_line[2]), (wall_line[3] + diaphragm_line[3])*0.5, min(wall_line[4], diaphragm_line[4])]
        #     else:
        #         line = [False, max(wall_line[1], diaphragm_line[1]), (wall_line[2] + diaphragm_line[2])*0.5, min(wall_line[3], diaphragm_line[3]), (wall_line[4] + diaphragm_line[4])*0.5]
        #
        #     basicprog['col'] = (1,0.3,0.1,0.4)
        #     axis = int(line[0])
        #     points = [[line[1+axis],line[2-axis] - glue_render_thickness],
        #                         [line[3+axis],line[2-axis] - glue_render_thickness],
        #                         [line[1+axis],line[2-axis] + glue_render_thickness],
        #                         [line[3+axis],line[2-axis] + glue_render_thickness]]
        #     if line[0]:
        #         points = np.flip(points, axis=1)
        #     data = np.array(((points - camera_center) * camera_zoom * axis_scale).flatten(),dtype=np.float32).tobytes()
        #     rect_buf.write(data)
        #     rect_vao.render(moderngl.TRIANGLE_STRIP)

        #show index of nearest line
        wall_lines = []
        distances = []
        for i in range(len(walls)):
            if active_walls[i]:
                cur_lines = points_to_lines(wall_to_points(walls[i]))
                wall_lines += [cur_lines[l] + [i, l] for l in range(len(cur_lines))] #vertical? y_lower, z_lower, y_higher, z_higher, wall id, line number
                distances += [calc_line_to_point_dist(line, mouse_pos_world) for line in cur_lines]

        if len(distances) > 0:
            i = np.argmin(distances)
            if distances[i] * camera_zoom < selection_dist:
                line = wall_lines[i]
                basicprog['col'] = (1,0.3,0.1,0.2)
                axis = int(line[0])
                points = [[line[1+axis],line[2-axis] - glue_render_thickness],
                                    [line[3+axis],line[2-axis] - glue_render_thickness],
                                    [line[1+axis],line[2-axis] + glue_render_thickness],
                                    [line[3+axis],line[2-axis] + glue_render_thickness]]
                if line[0]:
                    points = np.flip(points, axis=1)
                data = np.array(((points - camera_center) * camera_zoom * axis_scale).flatten(),dtype=np.float32).tobytes()
                rect_buf.write(data)
                rect_vao.render(moderngl.TRIANGLE_STRIP)
                if not (closest_wall_line[0] == line[5] and closest_wall_line[1] == line[6]):
                    ui_redraw = True
                    closest_wall_line = [line[5], line[6]]
        else:
            if not (closest_wall_line[0] is None):
                ui_redraw = True
            closest_wall_line = [None, None]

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

def calc_selection():
    global closest_dist_sq, closest_index, closest_pos, closest_type, closest_join

    closest_dist_sq = float('inf')
    closest_index = [0,0] #rectangle, point
    closest_pos = [0,0]
    closest_type = ""

    # walls
    for w in range(len(walls)):
        if active_walls[w]:
            points = wall_to_points(walls[w])
            for i in range(len(points)):
                dist_sq = (mouse_pos_world[0] - points[i][0])**2 + (mouse_pos_world[1] - points[i][1])**2
                if dist_sq < closest_dist_sq:
                    closest_dist_sq = dist_sq
                    closest_index = [w, i]
                    closest_pos = points[i]
                    closest_type = "wall"

    # diaphragms
    for w in range(len(diaphragms)):
        if active_diaphragms[w]:
            points = diaphragm_to_points(diaphragms[w])
            for i in range(len(points)):
                dist_sq = (mouse_pos_world[0] - points[i][0])**2 + (mouse_pos_world[1] - points[i][1])**2
                if dist_sq < closest_dist_sq:
                    closest_dist_sq = dist_sq
                    closest_index = [w, i]
                    closest_pos = points[i]
                    closest_type = "diaphragm"

    # joins
    # closest_join = [None, 0]
    # for i in range(len(wall_diaphragm_joins)):
    #     if wall_diaphragm_joins[i][5] == x :
    #         dist_sq = calc_line_to_point_dist([wall_diaphragm_joins[i][4]] + wall_diaphragm_joins[i][6:], mouse_pos_world)**2
    #         if dist_sq < closest_dist_sq - 0.01*wall_thickness:
    #             closest_join = [i, dist_sq]

def draw_ui():
    global ui_redraw, last_warnings, active_frames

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
        d.text((.01*window_size[1], .06*window_size[1]), "Tab/Esc: Toggle Viewer\ns: save\nAdd Objects:\n  v: vertical wall\n  h: horizontal wall\n  d: diaphragm\n  c: cut\nHighlighted Element:\n  x: delete element\n  f: add fold (shift: backwards)\n  ,/.: move in x (shift: faster)", font=fntsmall, fill=(255, 255, 255, 255)) #j: join wall edge to diaphragm edge

        #keyframes
        d.text((.24*window_size[1], .06*window_size[1]), split_text_list("keyframes: ", active_frames, 29), font=fntsmall, fill=(255, 255, 255, 255))

        #warnings
        warnings_txt = []
        for warning in warnings:
            warnings_txt.append(warning[0])
        d.text((.01*window_size[1], .36*window_size[1]), split_text_list("",warnings_txt,80), font=fntsmall, fill=(255, 0, 0, 255))

        #closest wall line
        if not (closest_wall_line[0] is None):
            d.text((.01*window_size[1], .335*window_size[1]), f"closest wall: {closest_wall_line}", font=fntsmall, fill=(255, 255, 255, 127))

        ui_texture.write(ui.tobytes())
    ui_vao.render(moderngl.TRIANGLE_STRIP)

def write_bridge_3d():
    global prog3d_vao

    rect_data = []
    list_indicies = []
    I = 0
    for x in range(0,bridge_length + x_step_small, x_step_small):
        active_walls = []
        for wall in walls:
            if x >= wall[0] and x < wall[1]:
                active_walls.append(True)
                rectangles_i, _ = wall_to_rects_and_points(wall)
                for rect in rectangles_i:
                    data = np.array([rect[0],rect[1],x,
                                rect[0]+rect[2],rect[1],x,
                                rect[0],rect[1]+rect[3],x,
                                rect[0]+rect[2],rect[1]+rect[3],x],dtype=np.float32)
                    rect_data.append(data)
                    for i in [0,1,2,1,2,3]:
                        list_indicies.append(i + I)
                    I += 4
            else:
                active_walls.append(False)

        calc_glue(active_walls, x)
        for gl in glue:
            axis = int(gl[2])
            points = np.array([[gl[axis],gl[1-axis] - glue_render_thickness, x],
                                [gl[axis]+gl[3],gl[1-axis] - glue_render_thickness, x],
                                [gl[axis],gl[1-axis] + glue_render_thickness, x],
                                [gl[axis]+gl[3],gl[1-axis] + glue_render_thickness, x]],dtype=np.float32)
            if gl[2]:
                points = np.concat((points[:,1,np.newaxis],points[:,0,np.newaxis],points[:,2,np.newaxis]),axis=1)
            rect_data.append(points.flatten())
            for i in [0,1,2,1,2,3]:
                list_indicies.append(i + I)
            I += 4

    for diaphragm in diaphragms:
        rectangles_i, _ = diaphragm_to_rects_and_points(diaphragm)
        for rect in rectangles_i:
            data = np.array([rect[0],rect[1],diaphragm[0],
                        rect[0]+rect[2],rect[1],diaphragm[0],
                        rect[0],rect[1]+rect[3],diaphragm[0],
                        rect[0]+rect[2],rect[1]+rect[3],diaphragm[0]],dtype=np.float32)
            rect_data.append(data)
            for i in [0,1,2,1,2,3]:
                list_indicies.append(i + I)
            I += 4

    rect_points = np.array(rect_data).flatten()
    indicies = np.array(list_indicies,dtype=np.uint32)

    prog3d_data_buf.orphan(4 * len(rect_points))
    prog3d_index_buf.orphan(4 * len(indicies))

    prog3d_data_buf.write(rect_points)
    prog3d_index_buf.write(indicies)

    prog3d_vao.release()
    prog3d_vao = ctx.vertex_array(prog3d, prog3d_data_buf, 'in_vert', index_buffer = prog3d_index_buf)

def render_bridge_3d():
    prog3d['forward'] = camera3d_forward
    prog3d['up'] = camera3d_up
    prog3d['right'] = camera3d_right
    prog3d['pos'] = camera3d_pos
    prog3d['sy_sx'] = window_size[1] / window_size[0]
    prog3d['col'] = [1, 1, 1, 0.5]
    prog3d_vao.render()

def draw_ui_3d():
    global ui_redraw

    if ui_redraw:
        ui_redraw = False
        ui = Image.new("RGBA", (int(ui_size[0] * screen_coord_scale[0]), int(ui_size[1] * screen_coord_scale[1])), (255, 255, 255, 0))
        d = ImageDraw.Draw(ui)

        #info
        d.text((.01*window_size[1], .01*window_size[1]), f"Controls: WASD+QE, shift to go faster, click and drag to rotate camera", font=fntsmall, fill=(255, 255, 255, 255))

        ui_texture.write(ui.tobytes())
    ui_vao.render(moderngl.TRIANGLE_STRIP)

def update_camera_vectors():
    global camera3d_forward, camera3d_up, camera3d_right
    camera3d_forward = [math.sin(camera3d_h)*math.cos(camera3d_v),math.sin(camera3d_v),-math.cos(camera3d_v)*math.cos(camera3d_h)]
    camera3d_up = [-math.sin(camera3d_v)*math.sin(camera3d_h),math.cos(camera3d_v),math.sin(camera3d_v)*math.cos(camera3d_h)]
    camera3d_right = [math.cos(camera3d_h),0,math.sin(camera3d_h)]

def camera_movement(window):
    global last_time, camera3d_pos
    cur_time = glfw.get_time()
    dt = cur_time - last_time

    if glfw.get_key(window,glfw.KEY_LEFT_SHIFT) or glfw.get_key(window,glfw.KEY_RIGHT_SHIFT):
        speed = camera3d_speed_fast
    else:
        speed = camera3d_speed_slow

    movement = [0,0,0]
    if glfw.get_key(window, glfw.KEY_W):
        movement[2] -= speed * dt
    if glfw.get_key(window, glfw.KEY_S):
        movement[2] += speed * dt
    if glfw.get_key(window, glfw.KEY_D):
        movement[0] += speed * dt
    if glfw.get_key(window, glfw.KEY_A):
        movement[0] -= speed * dt
    if glfw.get_key(window, glfw.KEY_Q):
        movement[1] -= speed * dt
    if glfw.get_key(window, glfw.KEY_E):
        movement[1] += speed * dt

    dpos = [camera3d_forward[0] * movement[2] + camera3d_right[0] * movement[0] + camera3d_up[0] * movement[1],
    camera3d_forward[1] * movement[2] + camera3d_right[1] * movement[0] + camera3d_up[1] * movement[1],
    camera3d_forward[2] * movement[2] + camera3d_right[2] * movement[0] + camera3d_up[2] * movement[1]]
    camera3d_pos = [camera3d_pos[0] + dpos[0], camera3d_pos[1] + dpos[1], camera3d_pos[2] + dpos[2]]
    last_time = cur_time

def refresh_keyframes():
    global active_frames, ui_redraw

    ui_redraw = True

    if mirror_along_x:
        mirror(walls, diaphragms)

    active_frames_set = set()
    for wall in walls:
        active_frames_set.add(wall[0])
        active_frames_set.add(wall[1])
    for diaphragm in diaphragms:
        active_frames_set.add(diaphragm[0])
    active_frames = list(active_frames_set)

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
    global ui_redraw, x, editmode, dragging_point
    global walls

    if (action == glfw.PRESS) or (action == glfw.REPEAT):
        if editmode:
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
        if editmode:
            if key == glfw.KEY_V: #vetical line
                if x > bridge_length/2 and mirror_along_x:
                    walls.append([bridge_length-min(x + 2 * x_step_large, bridge_length), bridge_length-x, mouse_pos_world[0], mouse_pos_world[1],True,8*wall_thickness])
                else:
                    walls.append([x, min(x + 2 * x_step_large, bridge_length), mouse_pos_world[0], mouse_pos_world[1],True,8*wall_thickness])
                refresh_keyframes()
            if key == glfw.KEY_H: #horizontal line
                if x > bridge_length/2 and mirror_along_x:
                    walls.append([bridge_length-min(x + 2 * x_step_large, bridge_length), bridge_length-x, mouse_pos_world[0], mouse_pos_world[1],False,8*wall_thickness])
                else:
                    walls.append([x, min(x + 2 * x_step_large, bridge_length), mouse_pos_world[0], mouse_pos_world[1],False,8*wall_thickness])
                refresh_keyframes()
            if key == glfw.KEY_D: #diaphragm
                diaphragms.append([min(x,bridge_length-x) if mirror_along_x else x, mouse_pos_world[0], mouse_pos_world[1], 8*wall_thickness, 8*wall_thickness])
                refresh_keyframes()
            if key == glfw.KEY_F:
                add_fold_control(window)
            if key == glfw.KEY_X:
                del_control()
            if key == glfw.KEY_COMMA:
                push_object_control(window, -1)
            if key == glfw.KEY_PERIOD:
                push_object_control(window, 1)
            if key == glfw.KEY_S:
                print_design_as_text()
            #if key == glfw.KEY_J:
            #    add_wall_diaphragm_join()
        if (key == glfw.KEY_ESCAPE) or (key == glfw.KEY_TAB):
            editmode = not editmode
            dragging_point = False
            ui_redraw = True

def del_control():
    if (not (closest_join[0] is None)) and (closest_join[1] ** 0.5 * camera_zoom < selection_dist):
        wall_diaphragm_joins.pop(closest_join[0])
    elif closest_dist_sq ** 0.5 * camera_zoom < selection_dist:
        if closest_type == "wall":
            if len(walls[closest_index[0]]) == 6:
                walls.pop(closest_index[0])
                refresh_keyframes()
                #handle joins
                # for i in range(len(wall_diaphragm_joins)-1, -1, -1):
                #     if wall_diaphragm_joins[i][0] == closest_index[0]:
                #         wall_diaphragm_joins.pop(i)
            elif closest_index[1] + 5 == len(walls[closest_index[0]]):
                walls[closest_index[0]].pop()
                #handle joins
                # for i in range(len(wall_diaphragm_joins)-1, -1, -1):
                #     if wall_diaphragm_joins[i][0] == closest_index[0] and wall_diaphragm_joins[i][2] + 1 == closest_index[1]:
                #         wall_diaphragm_joins.pop(i)
            elif closest_index[1] == 0:
                dist = walls[closest_index[0]][5]
                walls[closest_index[0]].pop(5)
                if walls[closest_index[0]][4]: #if vertical
                    walls[closest_index[0]][3] += dist
                else:
                    walls[closest_index[0]][2] += dist
                walls[closest_index[0]][4] = not walls[closest_index[0]][4]
                #handle joins
                # for i in range(len(wall_diaphragm_joins)-1, -1, -1):
                #     if wall_diaphragm_joins[i][0] == closest_index[0]:
                #         if wall_diaphragm_joins[i][2] == 0:
                #             wall_diaphragm_joins.pop(i)
                #         else:
                #             wall_diaphragm_joins[i][2] -= 1
            else:
                warn("can only delete walls from ends")
        elif closest_type == "diaphragm":
            if len(diaphragms[closest_index[0]]) == 5:
                diaphragms.pop(closest_index[0])
                refresh_keyframes()
            else: #shift the point to be deleted two points ahead, then delete extra data
                points = diaphragm_to_points(diaphragms[closest_index[0]])
                points += [points[0], points[1]]
                if closest_index[1] + 2 == len(diaphragms[closest_index[0]]): #doesn't work on last point so just use second to last
                    closest_index[1] -= 1
                cur_point = points[closest_index[1]]
                to_point = points[closest_index[1] + 2]

                move_diaphragm(diaphragms[closest_index[0]], [to_point[0] - cur_point[0], to_point[1] - cur_point[1]], closest_index[1])

                #2nd to last results in both inferred distances being zero (no zero-length distances to delete)
                #so if you delete the last 2 distances instead those distances will then be inferred. Similar for third to last except the last distance is a zero.
                if closest_index[1] + 4 >= len(diaphragms[closest_index[0]]):
                    diaphragms[closest_index[0]].pop()
                    diaphragms[closest_index[0]].pop()
                else:
                    diaphragms[closest_index[0]].pop(closest_index[1]+3)
                    diaphragms[closest_index[0]].pop(closest_index[1]+3)
                #handle joins
                #TODO: let them persist when possible
                # for i in range(len(wall_diaphragm_joins)-1, -1, -1):
                #     if wall_diaphragm_joins[i][1] == closest_index[0]:
                #         wall_diaphragm_joins.pop(i)
    else:
        warn("no object highlighted")

def list_to_python_dtypes(l):
    new_l = []
    for obj in l:
        cur_obj = []
        for item in obj:
            if type(item) == bool:
                cur_obj.append(bool(item))
            elif type(item) != float and type(item) != int:
                cur_obj.append(float(item))
            else:
                cur_obj.append(item)
        new_l.append(cur_obj)
    return new_l

def print_design_as_text():
    print(f"walls = {list_to_python_dtypes(walls)}\ndiaphragms = {list_to_python_dtypes(diaphragms)}") # \nwall_diaphragm_joins = {list_to_python_dtypes(wall_diaphragm_joins)}")

def add_fold_control(window):
    if closest_dist_sq ** 0.5 * camera_zoom < selection_dist:
        if glfw.get_key(window, glfw.KEY_LEFT_SHIFT) or glfw.get_key(window, glfw.KEY_RIGHT_SHIFT):
            direction = -1
        else:
            direction = 1

        if closest_type == "wall":
            if closest_index[1] + 5 == len(walls[closest_index[0]]):
                walls[closest_index[0]].append(direction*8*wall_thickness)
            elif closest_index[1] == 0:
                walls[closest_index[0]].insert(5,-8*wall_thickness*direction)
                if walls[closest_index[0]][4]: #if vertical
                    walls[closest_index[0]][2] += 8*wall_thickness*direction
                else:
                    walls[closest_index[0]][3] += 8*wall_thickness*direction
                walls[closest_index[0]][4] = not walls[closest_index[0]][4]

                #handle joins
                # for i in range(len(wall_diaphragm_joins)-1, -1, -1):
                #     if wall_diaphragm_joins[i][1] == closest_index[0]:
                #         wall_diaphragm_joins[i][2] += 1
            else:
                warn("no end highlighted")
        elif closest_type == "diaphragm":
            if closest_index[1]+4 < len(diaphragms[closest_index[0]]):
                diaphragms[closest_index[0]][closest_index[1]+4] -= 6*wall_thickness*direction
            if closest_index[1]+3 < len(diaphragms[closest_index[0]]):
                diaphragms[closest_index[0]][closest_index[1]+3] -= 6*wall_thickness*direction

            diaphragms[closest_index[0]].insert(closest_index[1]+3, 6*wall_thickness*direction)
            diaphragms[closest_index[0]].insert(closest_index[1]+3, 6*wall_thickness*direction)

            #handle joins
            # for i in range(len(wall_diaphragm_joins)-1, -1, -1):
            #     if wall_diaphragm_joins[i][1] == closest_index[0]:
            #         if wall_diaphragm_joins[i][3] > closest_index[1]:
            #             wall_diaphragm_joins[i][3] += 2
    else:
        warn("no object highlighted")

def push_object_control(window, direction):
    if closest_dist_sq ** 0.5 * camera_zoom < selection_dist:
        step_size = x_step_large if (glfw.get_key(window, glfw.KEY_LEFT_SHIFT) or glfw.get_key(window, glfw.KEY_RIGHT_SHIFT)) else x_step_small

        if closest_type == "wall":
            if walls[closest_index[0]][0] == x:
                walls[closest_index[0]][0] = min(max(walls[closest_index[0]][0] + step_size * direction, 0), walls[closest_index[0]][1] - x_step_small)
                refresh_keyframes()
            elif walls[closest_index[0]][1] == x:
                walls[closest_index[0]][1] = min(max(walls[closest_index[0]][1] + step_size * direction, walls[closest_index[0]][0] + x_step_small), bridge_length)
                refresh_keyframes()
            else:
                warn("not at start or end of object")
        elif closest_type == "diaphragm":
            diaphragms[closest_index[0]][0] = min(max(diaphragms[closest_index[0]][0] + step_size * direction, 0), bridge_length)
            refresh_keyframes()
    else:
        warn("no object highlighted")

def on_mouse_scroll_event(window, x_offset: float, y_offset: float):
    global camera_zoom, camera_center, mouse_pos_world
    if editmode:
        camera_zoom *= zoom_rate ** y_offset
        camera_center = zoom_rate ** -y_offset * (camera_center - mouse_pos_world) + mouse_pos_world
        mouse_pos_world = screen_to_world(mouse_pos_screen)

def on_mouse_position_event(window, x, y):
    global mouse_pos_screen, mouse_pos_world, camera_center, last_mouse_pos, dragging_point, closest_pos, point_offset_from_mouse, mouse_original, object_original
    global camera3d_h, camera3d_v
    mouse_pos_screen = (x,y)

    if editmode:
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
                    if closest_type == "wall":
                        obj = walls[closest_index[0]]
                    elif closest_type == "diaphragm":
                        obj = diaphragms[closest_index[0]]
                    point_offset_from_mouse = [closest_pos[0] - mouse_pos_world[0], closest_pos[1] - mouse_pos_world[1]]
                    mouse_original = mouse_pos_world.copy()
                    object_original = obj.copy()

                closest_pos = [point_offset_from_mouse[0] + mouse_pos_world[0], point_offset_from_mouse[1] + mouse_pos_world[1]] #just used as the visual point indicator
                mouse_offset = [mouse_pos_world[0] - mouse_original[0], mouse_pos_world[1] - mouse_original[1]]

                mouse_offset, closest_pos = snapping(mouse_offset, closest_pos, closest_type)

                obj = object_original.copy()
                if closest_type == "wall":
                    obj = move_wall(obj, mouse_offset, closest_index[1])
                    walls[closest_index[0]] = obj
                elif closest_type == "diaphragm":
                    obj = move_diaphragm(obj, mouse_offset, closest_index[1])
                    diaphragms[closest_index[0]] = obj
        else:
            dragging_point = False
            point_offset_from_mouse = None
            mouse_original = None
            object_original=None
    else:
        #rotate camera
        if glfw.get_mouse_button(window, glfw.MOUSE_BUTTON_LEFT) or glfw.get_mouse_button(window, glfw.MOUSE_BUTTON_MIDDLE):
            speed_scale = 1./ (window_size[0]**2 + window_size[1]**2)**0.5
            speed_horizontal = camera3d_speed_horizontal*speed_scale
            speed_vertical = camera3d_speed_vertical*speed_scale

            camera3d_v = min(max(camera3d_v - (mouse_pos_screen[1] - last_mouse_pos[1]) * speed_vertical,-1.57079632679),1.57079632679)
            camera3d_h += (mouse_pos_screen[0] - last_mouse_pos[0]) * speed_horizontal

            update_camera_vectors()

    last_mouse_pos = mouse_pos_screen

def move_wall(wall, mouse_offset, point_index):
    #move to position
    vh = (int(wall[4]) + point_index) % 2 == 0 #is it on a vertical->horizontal transition?
    i = point_index + 5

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

def move_diaphragm(diaphragm, mouse_offset, point_index):
    #move to position
    vh = (1 + point_index) % 2 == 0 #is it on a vertical->horizontal transition?
    i = point_index + 3

    if i > len(diaphragm):
        diaphragm[3] -= mouse_offset[1]

    if i >= 5:
        diaphragm[i - 2] += mouse_offset[int(not vh)]
    else:
        if vh:
            diaphragm[1] += mouse_offset[0]
        else:
            diaphragm[2] += mouse_offset[1]

    if i < len(diaphragm):
        diaphragm[i] -= mouse_offset[int(not vh)]

    if i >= 4 and i <= len(diaphragm):
        diaphragm[i - 1] += mouse_offset[int(vh)]
    else:
        if vh:
            diaphragm[2] += mouse_offset[1]
        else:
            diaphragm[1] += mouse_offset[0]

    if i < len(diaphragm) - 1:
        diaphragm[i + 1] -= mouse_offset[int(vh)]

    return diaphragm

def snapping(mouse_offset, closest_pos, object_type):
    #get rectangles for snapping
    rectangles = []
    for w in range(len(walls)):
        if active_walls[w]:
            rects_i, _ = wall_to_rects_and_points(walls[w])
            if w == closest_index[0] and closest_type == "wall":
                rects_i = rects_i[:max(closest_index[1]-2,0)] + rects_i[closest_index[1]+2:]
            rectangles += rects_i
    for d in range(len(diaphragms)):
        if diaphragms[d][0] == x and not (closest_index[0] == d and closest_type == "diaphragm"):
            rects_i, _ = diaphragm_to_rects_and_points(diaphragms[d])
            rectangles += rects_i

    snap_x, snap_y = snapping_offset(rectangles, closest_pos)

    if object_type == "wall":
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
    if editmode:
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

def diaphragm_to_points(diaphragm):
    points = []
    x, y, z = diaphragm[0:3]
    vertical = True
    for i in range(3, len(diaphragm)):
        points.append([y,z])
        if vertical:
            z += diaphragm[i]
        else:
            y += diaphragm[i]
        vertical = not vertical
    points.append([y,z])
    if vertical:
        points.append([y, diaphragm[2]])
    else:
        points.append([diaphragm[1], z])

    return points

def diaphragm_to_rects_and_points(diaphragm):
    points = diaphragm_to_points(diaphragm)
    rects = []
    lines = points_to_lines(points + [points[0]])
    active_lines = []
    for line in lines:
        if line[0]:
            active_lines.append(line)
    active_lines.sort(key=lambda l: l[1])
    z_coords = []
    for p in points:
        if not (p[1] in z_coords):
            z_coords.append(p[1])
    z_coords.sort()
    for i in range(len(z_coords) - 1):
        new = False
        start = 0
        for line in active_lines:
            if line[2] <= z_coords[i] and line[4] > z_coords[i]:
                new = not new
                if new:
                    start = line[1]
                else:
                    rects.append([start, z_coords[i], line[1] - start, z_coords[i + 1] - z_coords[i]])
    return rects, points

def points_to_lines(points): #line format: vertical?, y_lower, z_lower, y_higher, z_higher
    lines = []
    for i in range(len(points)-1):
        lines.append([points[i][0] == points[i+1][0],min(points[i][0],points[i+1][0]),min(points[i][1],points[i+1][1]),max(points[i][0],points[i+1][0]),max(points[i][1],points[i+1][1])])
    return lines

#glue format: y, z, vertical?, dist, wall 1 id, wall 2 id, line 1 index, line 2 index
#wall_list: walls to check, defaults to the editor's walls. Returns the glue list as well as setting the global one the renderer draws.
def calc_glue(active_walls, x, wall_list = None):
    global glue

    walls = globals()["walls"] if wall_list is None else wall_list

    wall_lines = []
    for i in range(len(walls)):
        if active_walls[i]:
            if not walls[i][1] == x: #don't show glue for walls at their ends since walls should be considered to not quite reach the ends (endpoint only for control)
                cur_lines = points_to_lines(wall_to_points(walls[i]))
                wall_lines += [cur_lines[l] + [i, l] for l in range(len(cur_lines))] #vertical? y_lower, z_lower, y_higher, z_higher, wall id, line number

    new_glue = []
    for i1 in range(len(wall_lines)):
        for i2 in range(1+i1,len(wall_lines)):
            if wall_lines[i1][0] == wall_lines[i2][0]: #same direction
                axis = int(wall_lines[i1][0])
                if abs(abs(wall_lines[i1][2-axis] - wall_lines[i2][2-axis]) - wall_thickness) < tolerance: #within gluing range perpendicularly
                    max_bottom = max(wall_lines[i1][1+axis],wall_lines[i2][1+axis])
                    min_top = min(wall_lines[i1][3+axis],wall_lines[i2][3+axis])
                    if min_top > max_bottom:
                        if axis == 1: #(vertical)
                            new_glue.append([(wall_lines[i1][1] + wall_lines[i2][1])/2, max_bottom, True, min_top-max_bottom, wall_lines[i1][5], wall_lines[i2][5], wall_lines[i1][6], wall_lines[i2][6]])
                        else:
                            new_glue.append([max_bottom, (wall_lines[i1][2] + wall_lines[i2][2])/2, False, min_top-max_bottom, wall_lines[i1][5], wall_lines[i2][5], wall_lines[i1][6], wall_lines[i2][6]])

    glue = new_glue
    return new_glue

#line format: vertical?, y_lower, z_lower, y_higher, z_higher
def calc_line_to_point_dist(line, point):
    if point[0] > line[1] and point[0] < line[3]: #horizontal line
        return abs(line[2] - point[1])
    elif point[1] > line[2] and point[1] < line[4]: #vertical line
        return abs(line[1] - point[0])
    else: #endpoints
        min_dist_sq = (line[1] - point[0]) ** 2 + (line[2] - point[1]) ** 2
        min_dist_sq = min(min_dist_sq, (line[3] - point[0]) ** 2 + (line[4] - point[1]) ** 2)
    return min_dist_sq ** 0.5


#join format: [wall index, diaphragm index, wall_line_index, diaphragm_line_index, Vertical?, x, y1, z1, y2, z2]
#wall_list, diaphragm_list: what to check, default to the editor's own
def calc_potential_joins(active_walls = None, x = None, all_lines = True, wall_list = None, diaphragm_list = None): #all_lines = False):
    walls = globals()["walls"] if wall_list is None else wall_list
    diaphragms = globals()["diaphragms"] if diaphragm_list is None else diaphragm_list

    wall_lines = []
    for i in range(len(walls)):
        if all_lines:
            cur_lines = points_to_lines(wall_to_points(walls[i]))
            wall_lines += [cur_lines[l] + [i, l] for l in range(len(cur_lines))]
        else:
            if active_walls[i]:
                if walls[i][1] == x or walls[i][0] == x: #don't show glue for walls at their ends since walls should be considered to not quite reach the ends (endpoint only for control)
                    cur_lines = points_to_lines(wall_to_points(walls[i]))
                    wall_lines += [cur_lines[l] + [i, l] for l in range(len(cur_lines))] #vertical? y_lower, z_lower, y_higher, z_higher, wall id, line number

    wall_lines_near = []
    if all_lines:
        wall_lines_near = wall_lines
    else: #discard lines too far away
        for line in wall_lines:
            if (calc_line_to_point_dist(line,mouse_pos_world) - 0.5*wall_thickness) * camera_zoom < selection_dist:
                wall_lines_near.append(line)

    diaphragm_lines = []
    for d in range(len(diaphragms)):
        if not all_lines and diaphragms[d][0] != x:
            continue
        points = diaphragm_to_points(diaphragms[d])
        lines = points_to_lines(points + [points[0]])
        for l in range(len(lines)):
            if all_lines:
                diaphragm_lines.append(lines[l] + [d, l])
            else: #discard lines too far away
                if (calc_line_to_point_dist(lines[l],mouse_pos_world) - 0.5*wall_thickness) * camera_zoom < selection_dist:
                    diaphragm_lines.append(lines[l] + [d, l])

    all_results = []
    all_result_identifiers = set()
    closest_i = None
    closest_dist = float('inf')
    for wi in range(len(wall_lines_near)):
        for di in range(len(diaphragm_lines)):
            if all_lines: #the normal case checks this earlier
                if not (walls[wall_lines_near[wi][5]][0] == diaphragms[diaphragm_lines[di][5]][0] or walls[wall_lines_near[wi][5]][1] == diaphragms[diaphragm_lines[di][5]][0]): #check x overlap
                    continue
            if wall_lines_near[wi][0] == diaphragm_lines[di][0]: #same direction
                axis = int(wall_lines_near[wi][0])
                if abs(abs(wall_lines_near[wi][2-axis] - diaphragm_lines[di][2-axis]) - 0.5 * wall_thickness) < 0.5 * wall_thickness:
                    max_bottom = max(wall_lines_near[wi][1+axis],diaphragm_lines[di][1+axis])
                    min_top = min(wall_lines_near[wi][3+axis],diaphragm_lines[di][3+axis])
                    if min_top > max_bottom:
                        if all_lines: #every join counts, the mouse position doesn't come into it (and doesn't exist outside the editor window)
                            identifier = (wall_lines_near[wi][5], diaphragm_lines[di][5], wall_lines_near[wi][6], diaphragm_lines[di][6])
                            if not identifier in all_result_identifiers:
                                all_result_identifiers.add(identifier)
                                all_results.append(list(identifier) + [wall_lines_near[wi][0], diaphragms[diaphragm_lines[di][5]][0]]) #add on direction, x position
                        else:
                            d1 = calc_line_to_point_dist(wall_lines_near[wi], mouse_pos_world)
                            d2 = calc_line_to_point_dist(diaphragm_lines[di], mouse_pos_world)
                            min_d = min(d1, d2)
                            if min_d < closest_dist:
                                valid = True #don't allow a diaphragm and wall to join more than once as that usually doesn't make physical sense
                                #TODO: allow if they have the same purpendicular position?
                                for join in wall_diaphragm_joins:
                                    if wall_lines_near[wi][5] == join[0] and  diaphragm_lines[di][5] == join[1]:
                                        valid = False
                                if valid:
                                    closest_dist = min_d
                                    closest_i = [wi, di]

    if all_lines:
        return all_results
    else:
        if not closest_i:
            return None, None
        return wall_lines_near[closest_i[0]], diaphragm_lines[closest_i[1]]

#join format: [wall index, diaphragm index, wall_line_index, diaphragm_line_index, Vertical?, x, y1, z1, y2, z2]
def add_wall_diaphragm_join():
    wall_line, diaphragm_line = calc_potential_joins(active_walls, x)

    if wall_line:
        if wall_line[0]: #vertical
            y1 = (wall_line[1] + diaphragm_line[1])*0.5
            z1 = max(wall_line[2], diaphragm_line[2])
            y2 = y1
            z2 = min(wall_line[4], diaphragm_line[4])
        else:
            y1 = max(wall_line[1], diaphragm_line[1])
            z1 = (wall_line[2] + diaphragm_line[2])*0.5
            y2 = min(wall_line[3], diaphragm_line[3])
            z2 = z1

        wall_diaphragm_joins.append([wall_line[5], diaphragm_line[5], wall_line[6], diaphragm_line[6], wall_line[0], x, y1, z1, y2, z2])

#join format: [wall index, diaphragm index, wall_line_index, diaphragm_line_index, Vertical?, x, y1, z1, y2, z2]
#wall format: x_start, x_end, y, z, vertical?, dist, +[dist]*n (signed dist)
#diaphragm format: x, y, z, dist, +[dist]*n (signed dist). Always starts vertical.
#line format: vertical?, y_lower, z_lower, y_higher, z_higher
def solve_join_constraints(walls, diaphragms, round_x = True, joins = [], update_join = True): #joins = wall_diaphragm_joins, update_join = True):
    for j in range(len(joins)):
        join = joins[j]
        wall = walls[join[0]]
        diaphragm = diaphragms[join[1]]

        #X position
        if abs(wall[0] - join[5]) < abs(wall[1] - join[5]): #consider diaphragm joined on the closest wall edge in x (not a perfect solution but probably will be fine)
            wall_end = False
            join_x = (wall[0] + diaphragm[0])/2
        else:
            wall_end = True
            join_x = (wall[1] + diaphragm[0])/2

        if round_x == True:
            join_x = round(join_x/x_step_small)*x_step_small

        wall[int(wall_end)] = join_x
        diaphragm[0] = join_x

        #purpendicular position
        wall_line = points_to_lines(wall_to_points(wall))[join[2]]
        diaphragm_points = diaphragm_to_points(diaphragm)
        diaphragm_line = points_to_lines(diaphragm_points + [diaphragm_points[0]])[join[3]]

        if wall_line[0]: #vertical
            y1 = (wall_line[1] + diaphragm_line[1])*0.5
            z1 = max(wall_line[2], diaphragm_line[2])
            y2 = y1
            z2 = min(wall_line[4], diaphragm_line[4])

            if wall_line[1] > y1: #keep lines offset by their thickness, assume they were always on the same side of eachother that they are now
                offset = wall_thickness*0.25
            else:
                offset = -wall_thickness*0.25

            move_wall(wall, [y1 + offset - wall_line[1],0],join[2])
            move_diaphragm(diaphragm, [y1 - offset - diaphragm_line[1],0],join[3])
        else:
            y1 = max(wall_line[1], diaphragm_line[1])
            z1 = (wall_line[2] + diaphragm_line[2])*0.5
            y2 = min(wall_line[3], diaphragm_line[3])
            z2 = z1

            if wall_line[2] > z1: #keep lines offset by their thickness, assume they were always on the same side of eachother that they are now
                offset = wall_thickness*0.25
            else:
                offset = -wall_thickness*0.25

            move_wall(wall, [0,z1 + offset - wall_line[2]],join[2])
            move_diaphragm(diaphragm, [0,z1 - offset - diaphragm_line[2]],join[3])

        if update_join:
            joins[j] = [join[0], join[1], join[2], join[3], join[4], join_x, y1, z1, y2, z2]

    return walls, diaphragms

def calc_all_glue_params(walls, glue_precalculated):
    wall_lines = {}
    for i in range(len(walls)):
        cur_lines = points_to_lines(wall_to_points(walls[i]))
        for l in range(len(cur_lines)):
            wall_lines[(i, l)] = cur_lines[l] #(wall id, line number) : [vertical? y_lower, z_lower, y_higher, z_higher]

    all_glue_params = []
    for glue in glue_precalculated:
        line1 = wall_lines[(glue[0],glue[2])]
        line2 = wall_lines[(glue[1],glue[3])]
        axis = line1[0]
        max_bottom = max(line1[1+axis],line2[1+axis])
        min_top = min(line1[3+axis],line2[3+axis])
        if axis == 1: #(vertical)
            all_glue_params.append([(line1[1] + line2[1])/2, max_bottom, True, min_top-max_bottom])
        else:
            all_glue_params.append([max_bottom, (line1[2] + line2[2])/2, False, min_top-max_bottom])

    return all_glue_params

#constraint for solver. does not happen in editor
def solver_constraints(walls, unquantized_walls, diaphragms, prev_quantized_height, all_glue_before_l = None, solver_diaphragm_joins_l = None): #glue format: y, z, vertical?, dist, wall 1 id, wall 2 id, line 1 index, line 2 index
    global all_glue_before

    #"is None" rather than truthiness: a design with no glue or no joins gives an empty list, which is a valid answer and must not be recalculated
    if all_glue_before_l is not None:
        all_glue_before = all_glue_before_l

    if all_glue_before is None:
        glue_ids = set()
        for x in range(0,bridge_length + x_step_small, x_step_small):
            active_walls = []
            for wall in walls:
                if x >= wall[0] and x < wall[1]:
                    active_walls.append(True)
                else:
                    active_walls.append(False)
            #use the returned list, the global one can be overwritten by the render thread in between
            for gl in calc_glue(active_walls, x, walls):
                identifier = (gl[4], gl[5], gl[6], gl[7])
                glue_ids.add(identifier)
        all_glue_before = sorted(glue_ids)

    global solver_diaphragm_joins

    if solver_diaphragm_joins_l is not None:
        solver_diaphragm_joins = solver_diaphragm_joins_l

    if solver_diaphragm_joins is None:
        solver_diaphragm_joins = calc_potential_joins(all_lines=True, wall_list=walls, diaphragm_list=diaphragms)

    #using the technique where the derivatives adjust an unquantized version but strength is calculated from the quantization (known as quantization aware training)
    walls, unquantized_walls, proportion, prev_quantized_height = height_constraint(unquantized_walls, diaphragms, prev_quantized_height)
    #stretching the height also stretches the one-thickness gap between glued layers. Put that right before anything else looks at the walls,
    #otherwise the intersection constraint sees squashed layers as collisions and pushes the walls apart (including along the bridge)
    walls = solve_glue_constraints(all_glue_before, walls)

    walls, diaphragms = solve_join_constraints(walls, diaphragms, False, solver_diaphragm_joins, False)
    walls = line_intersection_constraint(walls)
    walls, diaphragms = paper_area_constraint(walls, diaphragms)
    walls = paper_dimensions_constraint(walls)
    walls = enforce_top_surface_bounds(walls)
    walls = solve_glue_constraints(all_glue_before, walls)
    unquantized_walls = reverse_height_constraint(walls, proportion)

    return walls, unquantized_walls, diaphragms, prev_quantized_height

def solve_glue_constraints(all_glue_before, walls):
    for gl in all_glue_before:
        wall1 = walls[gl[0]]
        wall2 = walls[gl[1]]
        wall1_line = points_to_lines(wall_to_points(wall1))[gl[2]]
        wall2_line = points_to_lines(wall_to_points(wall2))[gl[3]]

        if wall1_line[0]: #vertical
            y = (wall1_line[1] + wall2_line[1])*0.5
            if wall1_line[1] > y: #keep lines offset by their thickness, assume they were always on the same side of eachother that they are now
                offset = wall_thickness*0.5
            else:
                offset = -wall_thickness*0.5

            if abs(wall1_line[1] - (y + offset)) > tolerance:
                all_correct = False

            move_wall(wall1, [y + offset - wall1_line[1],0],gl[2])
            move_wall(wall2, [y - offset - wall2_line[1],0],gl[3])
        else:
            z = (wall1_line[2] + wall2_line[2])*0.5

            if wall1_line[2] > z:
                offset = wall_thickness*0.5
            else:
                offset = -wall_thickness*0.5

            if abs(wall1_line[2] - (z + offset)) > tolerance:
                all_correct = False

            move_wall(wall1, [0,z + offset - wall1_line[2]],gl[2])
            move_wall(wall2, [0,z - offset - wall2_line[2]],gl[3])
    return walls

def sign(x):
    return float(x > 0) - float(x < 0)

#TODO: simplify wall to rects and points by using this instead?
def wall_to_lines_no_intersect(wall):
    points = wall_to_points(wall)
    vertical = not wall[4]
    lines = points_to_lines(points[0:2])
    for l in range(2, len(points)):
        offset = wall_thickness * sign(wall[4+l])
        if vertical:
            lines += points_to_lines([[points[l-1][0], points[l-1][1] + offset], points[l]])
        else:
            lines += points_to_lines([[points[l-1][0] + offset, points[l-1][1]], points[l]])
        vertical = not vertical

    return lines

def line_intersection_constraint(walls):
    lines = []
    for w in range(len(walls)):
        orig_lines = wall_to_lines_no_intersect(walls[w])
        lines += [orig_lines[l] + [w, l, walls[w][0], walls[w][1]] for l in range(len(orig_lines))] #format: Vertical? y1, z1, y2, z2, wall index, line index, x start, x end

    I = 0 #tracker of index of line list outer loop would have
    for w in range(len(walls)):
        wall = walls[w]
        x_start, x_end, y, z, vertical = wall[0:5]
        for i in range(5, len(wall)):
            dist = wall[i]

            if i > 5: #skip area covered by previous line
                offset = wall_thickness * sign(dist)
                dist -= offset
                if vertical:
                    z += offset
                else:
                    y += offset

            for l in range(I + i-4,len(lines)):
                line = lines[l]
                if vertical:
                    y1 = y - wall_thickness*0.5
                    y2 = y + wall_thickness*0.5
                    z1 = z - 0.5*wall_thickness*sign(dist)
                    z2 = z + dist + 0.5*wall_thickness*sign(dist)
                    if dist < 0:
                        z1, z2 = z2, z1
                else:
                    z1 = z - wall_thickness*0.5
                    z2 = z + wall_thickness*0.5
                    y1 = y - 0.5*wall_thickness*sign(dist)
                    y2 = y + dist + 0.5*wall_thickness*sign(dist)
                    if dist < 0:
                        y1, y2 = y2, y1

                line_dir = float(line[0])
                oy1 = line[1] - wall_thickness*0.5
                oy2 = line[3] + wall_thickness*0.5
                oz1 = line[2] - wall_thickness*0.5
                oz2 = line[4] + wall_thickness*0.5

                x_overlap = max(min(x_end, line[8]) - max(x_start, line[7]),0)
                y_overlap = max(min(y2, oy2) - max(y1, oy1),0)
                z_overlap = max(min(z2, oz2) - max(z1, oz1),0)

                if abs(x_overlap) > tolerance and abs(y_overlap) > tolerance and abs(z_overlap) > tolerance:
                    #direction: vector between the centers weighted to give more prominence to axis with a shorter overlap
                    direction = np.array([(x_start + x_end - line[7] - line[8])/x_overlap, (y1 + y2 - oy1 - oy2)/y_overlap, (z1 + z2 - oz1 - oz2)/z_overlap])
                    move_dists = [x_overlap/abs(direction[0]+1e-10), y_overlap/abs(direction[1]+1e-10), z_overlap/abs(direction[2]+1e-10)]
                    move_dist = min(move_dists)

                    #separate along that one axis only: moving by move_dist along it already clears the overlap, and moving along the other two as well
                    #meant a fraction of a mm of overlap in z slid whole walls several times as far along the bridge (their centers are far apart in x)
                    move_axis = move_dists.index(move_dist)
                    for axis in range(3):
                        if axis != move_axis:
                            direction[axis] = 0

                    #move objects
                    if direction[0] > 0: #this wall is further along the bridge than the other one: its start and the other's end are the ends that overlap
                        wall[0] += direction[0] * move_dist * 0.5
                        walls[line[5]][1] -= direction[0] * move_dist * 0.5
                    else:
                        wall[1] += direction[0] * move_dist * 0.5
                        walls[line[5]][0] -= direction[0] * move_dist * 0.5
                    i2 = int((direction[1+int(vertical)] > 0) != (dist > 0))
                    move_wall(wall, 0.5*direction[1:]*move_dist, i - 5 + i2)
                    i2 = int((direction[1+int(line[0])] > 0) == (walls[line[5]][5 + line[6]] > 0))
                    move_wall(walls[line[5]], -0.5*direction[1:]*move_dist, line[6] + i2)

            #advance to next line
            if vertical:
                z += dist
            else:
                y += dist
            vertical = not vertical
        I += len(wall)-5
    return walls

#wall format: x_start, x_end (not inclusive), y, z, vertical?, dist, +[dist]*n (signed dist)
#diaphragm format: x, y, z, dist, +[dist]*n (signed dist). Always starts vertical.
#join format: [wall index, diaphragm index, wall_line_index, diaphragm_line_index, Vertical?, x, y1, z1, y2, z2]
def mirror(walls, diaphragms):
    #mirror walls
    for w in range(len(walls)-1,-1,-1):
        if walls[w][0] > bridge_length/2: #remove walls on 2nd half
            walls.pop(w)
        elif walls[w][1] > bridge_length/2: #walls that extend over the halfway mark
            walls[w][1] = bridge_length - walls[w][0]
        else: #walls that are entirely on the close side
            new_wall = walls[w].copy()
            new_wall[0] = bridge_length - walls[w][1]
            new_wall[1] = bridge_length - walls[w][0]
            walls.append(new_wall)

    #mirror diaphragms
    for d in range(len(diaphragms)-1,-1,-1):
        if diaphragms[d][0] > bridge_length/2: #remove walls on 2nd half
            diaphragms.pop(d)
        else:
            new_diaphragm = diaphragms[d].copy()
            new_diaphragm[0] = bridge_length - diaphragms[d][0]
            diaphragms.append(new_diaphragm)
    return walls, diaphragms

def enforce_top_surface_bounds(walls):
    min_x_index = 0
    min_x = 1e10
    max_x_index = 0
    max_x = -1e10
    for s in deck_surfaces:
        walls[s[0]][0] = max(min(walls[s[0]][0], bridge_length), 0)
        walls[s[0]][1] = max(min(walls[s[0]][1], bridge_length), 0)
        if walls[s[0]][1] < walls[s[0]][0]:
            walls[s[0]][0], walls[s[0]][1] = walls[s[0]][1], walls[s[0]][0]
        if walls[s[0]][0] < min_x:
            min_x = walls[s[0]][0]
            min_x_index = s[0]
        if walls[s[0]][1] > max_x:
            max_x = walls[s[0]][1]
            max_x_index = s[0]
    #ensure it still reaches the ends
    if min_x > 0:
        walls[min_x_index][0] = 0
    if max_x < bridge_length:
        walls[max_x_index][1] = bridge_length
    #y direction
    for s in deck_surfaces:
        if (walls[s[0]][s[1] + 5] > 0) and (walls[s[0]][s[1] + 5] < 100):
            walls[s[0]][s[1] + 5] = 100
        elif (walls[s[0]][s[1] + 5] < 0) and (walls[s[0]][s[1] + 5] > -100):
            walls[s[0]][s[1] + 5] = -100
    return walls

def paper_dimensions_constraint(walls):
    #x
    for wall in walls:
        if wall[1] - wall[0] > max_wall_length:
            center = (wall[0] + wall[1])*0.5
            wall[0] = center - max_wall_length*0.5
            wall[1] = center + max_wall_length*0.5
    #y,z
    for wall in walls:
        sum_dist = 0
        for i in range(5, len(wall)):
            sum_dist += abs(wall[i])
        if sum_dist > max_wall_width:
            diff = max_wall_width / sum_dist
            for i in range(5, len(wall)):
                wall[i] *= diff
    return walls

def paper_area_constraint(walls, diaphragms):
    sum_wall_area = 0
    for wall in walls:
        sum_dist = 0
        for i in range(5, len(wall)):
            sum_dist += abs(wall[i])
        sum_wall_area += sum_dist * (wall[1] - wall[0])
    sum_diaphragm_area = 0
    for diaphragm in diaphragms:
        rects = diaphragm_to_rects_and_points(diaphragm)[0]
        for rect in rects:
            sum_diaphragm_area += rect[2] * rect[3]

    if sum_wall_area + sum_diaphragm_area > max_paper_area:
        diff = (-sum_wall_area + math.sqrt(sum_wall_area*sum_wall_area + 4*sum_diaphragm_area*max_paper_area))/(2*sum_diaphragm_area) #quadratic formula from diff^2*sum_diaphragm_area + diff*sum_wall_area = max_paper_area
        for wall in walls:
            wall[2] *= diff
            wall[3] *= diff
            for i in range(5, len(wall)):
                wall[i] *= diff
        for diaphragm in diaphragms:
            diaphragm[1] *= diff
            diaphragm[2] *= diff
            for i in range(3, len(diaphragm)):
                diaphragm[i] *= diff
    return walls, diaphragms

#TODO: figure out some way to let the heights at each end be independent without messing up geometry
#everything is measured on the walls passed in (never the editor's globals) so this gives the same answer in the solver's worker processes
def height_constraint(unquantized_walls, diaphragms, prev_quantized_height):
    points = wall_to_points(unquantized_walls[deck_surfaces[0][0]])
    top_height = points[deck_surfaces[0][1]][1]

    bottom_heights = []
    bottom_indicies = [] #[[w, p],[w,p]]
    for cur_x in [support_x_1, support_x_2]:
        active_walls = []
        for wall in unquantized_walls:
            if cur_x >= wall[0] and cur_x < wall[1]:
                active_walls.append(True)
            else:
                active_walls.append(False)

        min_height = 1e10
        wall_index = 0
        point_index = 0
        for w in range(len(unquantized_walls)):
            if active_walls[w]:
                points = wall_to_points(unquantized_walls[w])
                for p in range(len(points)):
                    if points[p][1] < min_height:
                        min_height = min(min_height, points[p][1])
                        wall_index = w
                        point_index = p

        bottom_heights.append(min_height)
        bottom_indicies.append([wall_index, point_index])

    #make both unquantized heights equal
    if abs(bottom_heights[1] - bottom_heights[0]) > tolerance:
        offset = (bottom_heights[1] - bottom_heights[0])*0.5
        move_wall(unquantized_walls[bottom_indicies[0][0]],[0,offset],bottom_indicies[0][1])
        move_wall(unquantized_walls[bottom_indicies[1][0]],[0,-offset],bottom_indicies[1][1])

    unquantized_height = top_height - (bottom_heights[0] + bottom_heights[1]) * 0.5
    #never round down to zero height, proportion has to stay invertible for reverse_height_constraint
    new_height = max(min(round(unquantized_height/rounded_height_increment)*rounded_height_increment,max_height),rounded_height_increment) - wall_thickness
    #stay at the current height until the unquantized height is clearly past the halfway point. Changing height disturbs the walls a little (glued layers get pulled back
    #to one thickness apart), which moves the unquantized height by a fraction of a mm: without this margin that is enough to flip back and forth between two heights on every call
    if prev_quantized_height is not None and abs(unquantized_height - prev_quantized_height) < rounded_height_increment*0.5 + height_snap_margin:
        new_height = prev_quantized_height
    proportion = new_height/unquantized_height

    #stretch unquantized walls to match height
    new_walls = []
    for wall_orig in unquantized_walls:
        wall = wall_orig.copy()
        wall[3] *= proportion
        vertical = wall[4]
        for i in range(5, len(wall)):
            if vertical:
                wall[i] *= proportion
            vertical = not vertical
        new_walls.append(wall)

    #if quantized height changed, stretch diaphragms to match
    #(diaphragms have no unquantized copy: they start out matching the design as drawn, then follow the quantized height)
    if prev_quantized_height is None:
        prev_quantized_height = unquantized_height
    if new_height != prev_quantized_height:
        diaphragm_proportion = new_height / prev_quantized_height
        for diaphragm in diaphragms:
            diaphragm[2] *= diaphragm_proportion
            for i in range(3, len(diaphragm)):
                if i % 2 == 1:
                    diaphragm[i] *= diaphragm_proportion

    #remember the height the diaphragms now match, otherwise they get rescaled again on every call
    prev_quantized_height = new_height

    return new_walls, unquantized_walls, proportion, prev_quantized_height

def reverse_height_constraint(walls, proportion):
    inv_proportion = 1./proportion

    new_walls = []
    for wall_orig in walls:
        wall = wall_orig.copy()
        wall[3] *= inv_proportion
        vertical = wall[4]
        for i in range(5, len(wall)):
            if vertical:
                wall[i] *= inv_proportion
            vertical = not vertical
        new_walls.append(wall)

    return new_walls

def warn(message):
    warnings.append([message, glfw.get_time()])

def main(window_name):
    global ctx, screen_coord_scale, initialized

    # Create a windowed mode window and its OpenGL context
    glfw.init()
    glfw.window_hint(glfw.SAMPLES,4)
    glfw.window_hint(glfw.RESIZABLE,True)
    window = glfw.create_window(1280, 720, window_name, None, None)

    screen_coord_scale = glfw.get_window_content_scale(window)

    # Make the window's context current
    glfw.make_context_current(window)

    ctx = moderngl.create_context()
    ctx.viewport = (0,0) + glfw.get_framebuffer_size(window)
    init()
    initialized = True
    setup(window)

    glfw.set_framebuffer_size_callback(window, resize)
    glfw.set_key_callback(window, on_key_event)
    glfw.set_cursor_pos_callback(window, on_mouse_position_event)
    glfw.set_scroll_callback(window, on_mouse_scroll_event)
    glfw.set_mouse_button_callback(window, on_mouse_button_event)

    # Loop until the user closes the window
    while not glfw.window_should_close(window):
        # Render here, e.g. using pyOpenGL
        render(window)

        # Swap front and back buffers
        glfw.swap_buffers(window)

        # Poll for and process events
        glfw.poll_events()

    glfw.terminate()

    print("Design at close:")
    print_design_as_text()

if __name__ == "__main__":
    main("Bridge Editor")
