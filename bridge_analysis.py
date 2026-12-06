
import math
import matplotlib.pyplot as plt
import bridgeeditor as be
from datetime import datetime

E, MU = 4000, 0.2                          # matboard (BDP handout)
SIG_T, SIG_C, TAU, TAU_GLUE = 30, 6, 4, 2  # MPa
T = be.wall_thickness                      # 1.27 mm
PLATE = math.pi ** 2 * E / (12 * (1 - MU ** 2))   # plate buckling: k * PLATE * (t/b)^2
SPAN = 1200
SUPPORT = 25            # editor x of the left support (1250 mm bridge centred on the span)
AXLES = (0, 176, 340, 516, 680, 856)       # axle positions from the first axle, mm

# Later passes: far freight = 1.10 x near freight, locomotive = 1.39 x heaviest freight.
# That shape is scaled to the 452 N base-case weight; the failure load does not depend on the scale.
LATER_SCALE = 452 / (1.39 * 1.10 + 1.0 + 1.10)
LOAD_CASES = {                             # car weights in N, locomotive first
    "Load Case 1": [400 / 3, 400 / 3, 400 / 3],
    "Load Case 2 base": [182, 135, 135],
    "Load Case 2 later passes": [1.39 * 1.10 * LATER_SCALE, 1.0 * LATER_SCALE, 1.10 * LATER_SCALE],
}
MOMENT_MODES = ("tension", "compression", "flange buckling", "tip buckling", "web buckling")


def envelopes(cars):
    """Largest shear force and bending moment at each mm of the span as the
    train crosses in either direction.  They peak when an axle is at that
    point or at a support, so only those train positions (and 1 mm either
    side) are checked."""
    loads = []
    for w in cars:                 # two equal axles per car
        loads.append(w / 2)
        loads.append(w / 2)

    V_env = [0.0] * (SPAN + 1)
    M_env = [0.0] * (SPAN + 1)
    for order in (loads, loads[::-1]):          # locomotive leading, then trailing
        for x in range(SPAN + 1):
            # first-axle positions that put an axle at x or at a support, and 1 mm either side
            starts = set()
            for a in AXLES:
                for p in (0, x, SPAN):
                    for d in (-1, 0, 1):
                        starts.add(p - a + d)

            for s in starts:
                RA = 0.0           # left support reaction
                left = 0.0         # load left of x
                at_x = 0.0         # load exactly at x
                m_left = 0.0       # moment about x of the loads left of x
                for a, w in zip(AXLES, order):
                    p = s + a
                    if p < 0 or p > SPAN:
                        continue   # axle not on the span
                    RA += w * (SPAN - p) / SPAN
                    if p < x:
                        left += w
                        m_left += w * (x - p)
                    elif p == x:
                        at_x += w

                M = RA * x - m_left
                if M > M_env[x]:
                    M_env[x] = M
                V_left = RA - left            # shear just left of x
                V_right = V_left - at_x       # shear just right of x
                if x > 0 and abs(V_left) > V_env[x]:
                    V_env[x] = abs(V_left)
                if x < SPAN and abs(V_right) > V_env[x]:
                    V_env[x] = abs(V_right)
    return V_env, M_env


def section(walls, x, glue_precalculated = None, glue_params = None):
    """Cross-section at editor x.  Returns the moment (N*mm) or shear force (N)
    that fails each mode, the webs, and the shear stress per N of shear
    (shear buckling is worked out later because it needs the diaphragm spacing)."""
    active = []
    for wall in walls:
        #consider walls only as strong as their weakest section in the interval
        #consider absolute start of wall to have no strength as well, as there is a point between the joint of two sections where neither section is (except at start)
        active.append(wall[0]  <= x < wall[1])

    rects = []      # every piece of matboard: [y, z, width, height]
    flat = []       # horizontal plate centre lines: (y1, y2, z)
    upright = []    # vertical plate centre lines: (y, z1, z2)
    for i in range(len(walls)):
        if not active[i]:
            continue
        rects += be.wall_to_rects_and_points(walls[i])[0]
        pts = be.wall_to_points(walls[i])
        for j in range(len(pts) - 1):
            y1, z1 = pts[j]
            y2, z2 = pts[j + 1]
            if z1 == z2 and y1 != y2:
                flat.append((min(y1, y2), max(y1, y2), z1))
            elif y1 == y2 and z1 != z2:
                upright.append((y1, min(z1, z2), max(z1, z2)))

    # area, centroid height, second moment of area, top and bottom of the section
    A = 0.0
    Az = 0.0
    for y, z, b, h in rects:
        A += b * h
        Az += b * h * (z + h / 2)
    zbar = Az / A
    I = 0.0
    tops = []
    bottoms = []
    for y, z, b, h in rects:
        I += b * h ** 3 / 12 + b * h * (z + h / 2 - zbar) ** 2
        tops.append(z + h)
        bottoms.append(z)
    top = max(tops)
    bottom = min(bottoms)

    def Q(cut):
        """First moment of the area above z = cut, about the centroid."""
        total = 0.0
        for y, z, b, h in rects:
            if z + h > cut:
                lo = max(z, cut)
                total += b * (z + h - lo) * ((z + h + lo) / 2 - zbar)
        return total

    width_at_centroid = 0.0
    for y, z, b, h in rects:
        if z < zbar < z + h:
            width_at_centroid += b
    tau_per_V = Q(zbar) / (I * width_at_centroid)     # shear stress per N of shear force
    sigma_top = (top - zbar) / I                     # top-flange stress per N*mm of moment

    # glue: total glued width at each height
    glue_width = {}
    if glue_params is None:              # no precalculated glue: find it for this section
        for g in be.calc_glue(active, x, walls):   # [y, z, vertical?, length, ...]
            if not g[2]:                 # horizontal glue line
                z = round(g[1], 3)
                glue_width[z] = glue_width.get(z, 0) + g[3]
    else:
        glue_width = {}
        for g in range(len(glue_precalculated)):
            if active[glue_precalculated[g][0]] and active[glue_precalculated[g][1]]:
                if not glue_params[g][2]:
                    z = round(glue_params[g][1], 3)
                    glue_width[z] = glue_width.get(z, 0) + glue_params[g][3]

    # top flange: the highest horizontal plate, plus any plates glued straight under it
    heights = []
    for y1, y2, z in flat:
        heights.append(z)
    z_deck = max(heights)
    deck_ys = []                     # y of the ends of the top plates
    for y1, y2, z in flat:
        if abs(z - z_deck) < 0.1:
            deck_ys.append(y1)
            deck_ys.append(y2)
    deck_left = min(deck_ys)
    deck_right = max(deck_ys)

    def flange_t(y):
        """Thickness of the top flange at y: the top plate and the plates stacked under it."""
        n = 0
        while True:
            found = False
            for y1, y2, z in flat:
                if y1 <= y <= y2 and abs(z - (z_deck - n * T)) < 0.1:
                    found = True
            if not found:
                return n * T
            n += 1

    # webs: vertical plates crossing the centroid; plates glued side by side count as one thicker web
    webs = []                        # [y, t, z of top centre line, height]
    for y, z1, z2 in sorted(upright):
        if z1 < zbar < z2:
            if len(webs) > 0 and y - webs[-1][0] < T + 0.1:
                webs[-1][1] += T
            else:
                webs.append([y, T, z2, z2 - z1])
    web_ys = []                      # webs under the top flange
    for web in webs:
        if deck_left - T <= web[0] <= deck_right + T:
            web_ys.append(web[0])

    # A mode is only added if the section has something that can fail that way
    # (e.g. no glue lines means no glue check).
    cap = {}
    cap["tension"] = SIG_T * I / (zbar - bottom)
    cap["compression"] = SIG_C * I / (top - zbar)
    cap["shear"] = TAU / tau_per_V

    # flange between two webs: k = 4, b = web spacing
    flange = []
    for i in range(len(web_ys) - 1):
        b = web_ys[i + 1] - web_ys[i]
        t = flange_t((web_ys[i] + web_ys[i + 1]) / 2)
        if t > 0:
            flange.append(4 * PLATE * (t / b) ** 2 / sigma_top)
    if len(flange) > 0:
        cap["flange buckling"] = min(flange)

    # flange tips beyond the outer webs: k = 0.425, b = web centre line to the deck edge
    tips = []
    if len(web_ys) > 0:
        for edge, web in ((deck_left, web_ys[0]), (deck_right, web_ys[-1])):
            overhang = abs(edge - web)
            if overhang > 2 * T:
                b = overhang + T / 2
                t = flange_t(edge)
                tips.append(0.425 * PLATE * (t / b) ** 2 / sigma_top)
    if len(tips) > 0:
        cap["tip buckling"] = min(tips)

    # webs in bending: k = 6, b = height from the centroid to the top of the web
    web_bending = []
    for y, t, z_top_web, h in webs:
        hc = z_top_web + T / 2 - zbar
        web_bending.append(6 * PLATE * (t / hc) ** 2 * I / hc)
    if len(web_bending) > 0:
        cap["web buckling"] = min(web_bending)

    # glue: tau = V Q / (I b) at each glued height
    glue = []
    for z, b in glue_width.items():
        glue.append(TAU_GLUE * I * b / Q(z))
    if len(glue) > 0:
        cap["glue"] = min(glue)

    return cap, webs, tau_per_V


ENVELOPES = {}         # train envelopes, worked out on the first solve and reused after


def solve(walls, diaphragm_list):
    """Analyse one design: the walls and diaphragms lists from the editor.
    Returns {load case name: (train weight, {mode: lowest FOS along the span})}."""
    diaphragms = []
    for d in diaphragm_list:
        diaphragms.append(d[0] - SUPPORT)
    diaphragms.sort()

    results = {}
    sections = {}      # cross-sections already worked out, keyed by which walls are present
    for name, cars in LOAD_CASES.items():
        #FOSs = []

        if name not in ENVELOPES:
            ENVELOPES[name] = envelopes(cars)      # depends only on the train, not the bridge
        V, M = ENVELOPES[name]

        weight = sum(cars)
        lowest = {}    # lowest FOS of each mode along the span
        for x in range(SPAN + 1): #TODO: make sure this isn't making the first and last 2.5cm too weak
            key = []
            for wall in walls:
                key.append(wall[0] <= x + SUPPORT < wall[1])
            key = tuple(key)
            if key not in sections:
                sections[key] = section(walls, x + SUPPORT)
            cap, webs, tau_per_V = sections[key]

            # diaphragm spacing a around x (the larger panel if x is on a diaphragm);
            # stays 0 if there is no diaphragm on one side of x
            a = 0.0
            for i in range(len(diaphragms) - 1):
                if diaphragms[i] <= x <= diaphragms[i + 1]:
                    a = max(a, diaphragms[i + 1] - diaphragms[i])

            # shear buckling of each web: k = 5, h = web height, a = diaphragm spacing
            shear_buckling = []
            for y, t, z_top_web, h in webs:
                if a > 0:
                    tau_cr = 5 * PLATE * ((t / h) ** 2 + (t / a) ** 2)
                else:
                    tau_cr = 5 * PLATE * (t / h) ** 2      # no diaphragm on one side: no help from a
                shear_buckling.append(tau_cr / tau_per_V)

            capacities = dict(cap)
            if len(shear_buckling) > 0:
                capacities["shear buckling"] = min(shear_buckling)
            for mode, capacity in capacities.items():
                if mode in MOMENT_MODES:
                    demand = M[x]
                else:
                    demand = V[x]
                if demand > 0:
                    fos = capacity / demand
                    if mode not in lowest or fos < lowest[mode]:
                        lowest[mode] = fos
            #FOSs.append(M[x] / capacities['shear buckling'])

        plt.plot(range(25,1226),V)
        plt.xlabel(name)
        plt.savefig(f"../SFE_{name}_{str(datetime.now())}.svg")
        plt.close()
        plt.plot(range(25,1226),M)
        plt.xlabel(name)
        plt.savefig(f"../BME_{name}_{str(datetime.now())}.svg")
        plt.close()
        results[name] = (weight, lowest)
    return results

#TODO: add self weight to shear and moments
def solve_case(walls, diaphragm_list, case, glue_precalculated):
    """Analyse editor wall and diaphragm lists under one case, returning factor of safety."""
    diaphragms = []
    for d in diaphragm_list:
        diaphragms.append(d[0] - SUPPORT)
    diaphragms.sort()

    cars = LOAD_CASES[case]
    if case not in ENVELOPES:
        ENVELOPES[case] = envelopes(cars)      # depends only on the train, not the bridge
    V, M = ENVELOPES[case]

    glue_params = be.calc_all_glue_params(walls, glue_precalculated)

    lowest = {}    # lowest FOS of each mode along the span
    for x in range(SPAN + 1): #TODO: make sure this isn't making the first and last 2.5cm too weak
        cap, webs, tau_per_V = section(walls, x + SUPPORT, glue_precalculated, glue_params)

        # diaphragm spacing a around x (the larger panel if x is on a diaphragm);
        # stays 0 if there is no diaphragm on one side of x
        a = 0.0
        for i in range(len(diaphragms) - 1):
            if diaphragms[i] <= x <= diaphragms[i + 1]:
                a = max(a, diaphragms[i + 1] - diaphragms[i])

        # shear buckling of each web: k = 5, h = web height, a = diaphragm spacing
        shear_buckling = []
        for y, t, z_top_web, h in webs:
            if a > 0:
                tau_cr = 5 * PLATE * ((t / h) ** 2 + (t / a) ** 2)
            else:
                tau_cr = 5 * PLATE * (t / h) ** 2      # no diaphragm on one side: no help from a
            shear_buckling.append(tau_cr / tau_per_V)

        capacities = dict(cap)
        if len(shear_buckling) > 0:
            capacities["shear buckling"] = min(shear_buckling)
        for mode, capacity in capacities.items():
            if mode in MOMENT_MODES:
                demand = M[x]
            else:
                demand = V[x]
            if demand > 0:
                fos = capacity / demand
                if mode not in lowest or fos < lowest[mode]:
                    lowest[mode] = fos

    return lowest

def print_results(results):
    for name, (weight, lowest) in results.items():
        print()
        print(name, "- train weight", weight, "N")
        for mode in sorted(lowest, key=lowest.get):
            print("  ", mode, ": FOS", lowest[mode], ", fails at", lowest[mode] * weight, "N")
        worst = min(lowest, key=lowest.get)
        print("  fails first by", worst, ": maximum train weight", lowest[worst] * weight, "N")


if __name__ == "__main__":
    print_results(solve(be.walls, be.diaphragms))
