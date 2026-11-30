import bridgeeditor as be
import bridge_analysis as ba
import threading
import time
import numpy as np

PARAM_TEST_INCREMENT_YZ = 0.1
PARAM_TEST_INCREMENT_X = 1

ADJUST_SPEED = 100

CONSTRAINT_SUBSTEPS = 100

def get_params():
    params = []
    indices = []
    increments = []
    for w in range(len(be.unquantized_walls)):
        for p in range(len(be.unquantized_walls[w])):
            if type(be.unquantized_walls[w][p]) != bool:
                params.append(be.unquantized_walls[w][p])
                indices.append([0,w,p])
                if p > 2:
                    increments.append(PARAM_TEST_INCREMENT_X)
                else:
                    increments.append(PARAM_TEST_INCREMENT_YZ)
    for d in range(len(be.diaphragms)):
        for p in range(len(be.diaphragms[d])):
            params.append(be.diaphragms[d][p])
            indices.append([1,d,p])
            if p == 0:
                increments.append(PARAM_TEST_INCREMENT_X)
            else:
                increments.append(PARAM_TEST_INCREMENT_YZ)

    return np.array(params, dtype=np.float32), np.array(indices), np.array(increments)

if __name__ == "__main__":
    history = []

    render = threading.Thread(target=be.main, args = ["Bridge Solver"])
    render.start()

    while not be.initialized:
        time.sleep(0.05)

    be.solver_constraints()

    while render.is_alive():
        params, indices, increments = get_params()
        derivatives = np.zeros(params.shape)

        lowest = ba.solve_case(be.walls, be.diaphragms, "Load Case 2 later passes")
        history.append(lowest)
        base = lowest[min(lowest, key=lowest.get)]

        print("-"*100,"\n","base:",base)

        for p in range(len(params)):
            if indices[p][0] == 0:
                be.walls[indices[p][1]][indices[p][2]] += increments[p]
                lowest = ba.solve_case(be.walls, be.diaphragms, "Load Case 2 later passes")
                new = lowest[min(lowest, key=lowest.get)]
                be.walls[indices[p][1]][indices[p][2]] -= increments[p]
            else:
                be.diaphragms[indices[p][1]][indices[p][2]] += increments[p]
                lowest = ba.solve_case(be.walls, be.diaphragms, "Load Case 2 later passes")
                new = lowest[min(lowest, key=lowest.get)]
                be.diaphragms[indices[p][1]][indices[p][2]] -= increments[p]
            derivatives[p] = (new - base) / increments[p]
            print(f"param:{p}, {new}")
        print(derivatives)

        derivatives *= ADJUST_SPEED / CONSTRAINT_SUBSTEPS

        for i in range(CONSTRAINT_SUBSTEPS):
            for p in range(len(params)):
                if indices[p][0] == 0:
                    be.unquantized_walls[indices[p][1]][indices[p][2]] += derivatives[p] * ADJUST_SPEED
                else:
                    be.diaphragms[indices[p][1]][indices[p][2]] += derivatives[p] * ADJUST_SPEED
            be.solver_constraints()
