import bridgeeditor as be
import svgwrite

be.refresh_keyframes()

frames = sorted(be.active_frames)

for x in frames:
    dwg = svgwrite.Drawing(size=('200mm', '200mm'))

    for wall in be.walls:
        color = "rgb(0,0,0)"
        if wall[0] == x:
            color = "rgb(0,100,0)"
        elif wall[1] == x:
            color = "rgb(100,0,0)"
        elif x < wall[0] or x > wall[1]:
            continue
        points = be.wall_to_points(wall)
        for point in points:
            point[1] *= -1
            point[0] += 100
            point[1] += 100
            point[0] *= 3.77952754934
            point[1] *= 3.77952754934
        dwg.add(dwg.polyline(points=points,stroke=color,stroke_width="2",fill="none"))

    for diaphragm in be.diaphragms:
        if diaphragm[0] != x:
            continue
        rects = be.diaphragm_to_rects_and_points(diaphragm)[0]
        for re in rects:
            dwg.add(dwg.rect(
                insert=((re[0]+100)*3.77952754934, (-re[1]+100)*3.77952754934 - re[3]*3.77952754934),
                size=(re[2]*3.77952754934, re[3]*3.77952754934),
                fill=f"rgb(100,100,100)",
            ))


    dwg.saveas(f"../bridge_sections/section_{int(x)}.svg")
