import bridgeeditor as be
from random import random
import svgwrite

dwg = svgwrite.Drawing(size=(1016, 813))

dwg.add(
    dwg.rect(
        insert=(0, 0),
        size=(1016, 813),
        fill='rgb(255, 255, 255)',  # Or use hex codes like '#323232' or color names like 'black'
    )
)

for w in range(len(be.walls)):
    wall = be.walls[w]
    sum = 0
    for i in range(5, len(wall)):
        sum += abs(wall[i])
    print(f"wall {w}: {wall[1] - wall[0]} x {sum}")

    rect = dwg.rect(
        insert=(500, 500),
        size=(wall[1] - wall[0], sum),
        fill=f"rgb({int(random()*50)},{int(random()*50)},{205+int(random()*50)})",
    )
    dwg.add(rect)

for d in range(len(be.diaphragms)):
    rects = be.diaphragm_to_rects_and_points(be.diaphragms[d])[0]
    for re in rects:
        print(f"diaphragm {d}: {re[2]}x{re[3]}")
        rect = dwg.rect(
            insert=(500, 500),
            size=(re[2], re[3]),
            fill=f"rgb({int(random()*50)},{155+int(random()*50)},{int(random()*50)})",
        )
        dwg.add(rect)

dwg.saveas("areas.svg")

sum_wall_area = 0
for wall in be.walls:
    sum_dist = 0
    for i in range(5, len(wall)):
        sum_dist += abs(wall[i])
    sum_wall_area += sum_dist * (wall[1] - wall[0])
sum_diaphragm_area = 0
for diaphragm in be.diaphragms:
    rects = be.diaphragm_to_rects_and_points(diaphragm)[0]
    for rect in rects:
        sum_diaphragm_area += rect[2] * rect[3]

print((sum_wall_area + sum_diaphragm_area) / (1016*813))

print(be.walls[22])
