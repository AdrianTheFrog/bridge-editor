import bridgeeditor as be
import bridge_analysis as ba
import threading
import time
import numpy as np
from copy import deepcopy
import concurrent.futures

PARAM_TEST_INCREMENT_YZ = 0.01
PARAM_TEST_INCREMENT_X = 1

ADJUST_SPEED = .3

CONSTRAINT_SUBSTEPS = 100.
PRE_CONSTRAINT_STEPS = 10

NUM_THREADS = 15

# https://www.geeksforgeeks.org/deep-learning/adam-optimizer/
#optimizer
MOMENTUM_DECAY = 0.9
VARIANCE_DECAY = 0.999

def get_params():
    indices = []
    increments = []
    for w in range(len(be.unquantized_walls)):
        for p in range(len(be.unquantized_walls[w])):
            if type(be.unquantized_walls[w][p]) != bool:
                indices.append([0,w,p])
                if p < 2:
                    increments.append(PARAM_TEST_INCREMENT_X)
                else:
                    increments.append(PARAM_TEST_INCREMENT_YZ)
    for d in range(len(be.diaphragms)):
        for p in range(len(be.diaphragms[d])):
            indices.append([1,d,p])
            if p == 0:
                increments.append(PARAM_TEST_INCREMENT_X)
            else:
                increments.append(PARAM_TEST_INCREMENT_YZ)

    return np.array(indices), np.array(increments)

def test(p, walls, unquantized_walls, diaphragms, prev_quantized_height, indices, increments, base, all_glue_before, diaphragm_joins):
    wallsBefore, unquantized_wallsBefore, diaphragmsBefore, prev_quantized_heightBefore = deepcopy(walls), deepcopy(unquantized_walls), deepcopy(diaphragms), prev_quantized_height
    wallsBefore, unquantized_wallsBefore, diaphragmsBefore, prev_quantized_heightBefore = be.solver_constraints(wallsBefore, unquantized_wallsBefore, diaphragmsBefore, prev_quantized_heightBefore, all_glue_before, diaphragm_joins)
    lowest = ba.solve_case(wallsBefore, diaphragmsBefore, "Load Case 2 later passes", be.all_glue_before)
    new_base = lowest[min(lowest, key=lowest.get)]
    if indices[p][0] == 0:
        unquantized_wallsBefore[indices[p][1]][indices[p][2]] += increments[p]
    else:
        diaphragmsBefore[indices[p][1]][indices[p][2]] += increments[p]
    w1 = unquantized_wallsBefore[0].copy()
    wallsBefore, unquantized_wallsBefore, diaphragmsBefore, prev_quantized_heightBefore = be.solver_constraints(wallsBefore, unquantized_wallsBefore, diaphragmsBefore, prev_quantized_heightBefore, all_glue_before, diaphragm_joins)
    w2 = unquantized_wallsBefore[0].copy()
    lowest = ba.solve_case(wallsBefore, diaphragmsBefore, "Load Case 2 later passes", be.all_glue_before)
    new = lowest[min(lowest, key=lowest.get)]
    if p < 10:
        print(p, f"base: {new_base}, new: {new}", w1, w2)
    return (new - new_base) / increments[p]

# def test_range(start, end, walls, unquantized_walls, diaphragms, prev_quantized_height, indices, increments, base):
#     derivs = []
#     for p in range(start, end):
#         derivs.append(test(p, walls, unquantized_walls, diaphragms, prev_quantized_height, indices, increments, base))


if __name__ == "__main__":
    history = []

    render = threading.Thread(target=be.main, args = ["Bridge Solver"])
    render.start()

    while not be.initialized:
        time.sleep(0.05)

    indices, increments = get_params()
    momentums = np.zeros(increments.shape)
    variances = np.zeros(increments.shape)

    t = 1

    walls, unquantized_walls, diaphragms = be.walls, be.unquantized_walls, be.diaphragms
    prev_quantized_height = None

    while render.is_alive():

        for i in range(PRE_CONSTRAINT_STEPS):
            walls, unquantized_walls, diaphragms, prev_quantized_height = be.solver_constraints(walls, unquantized_walls, diaphragms, prev_quantized_height)

        lowest = ba.solve_case(walls, diaphragms, "Load Case 2 later passes", be.all_glue_before)
        history.append(lowest)
        base = lowest[min(lowest, key=lowest.get)]

        print("-"*100,"\n","base:",base)

        start = time.perf_counter()

        with concurrent.futures.ProcessPoolExecutor(max_workers=NUM_THREADS) as executor:
            future_index = {executor.submit(test, p, walls, unquantized_walls, diaphragms, prev_quantized_height, indices, increments, base, be.all_glue_before, be.solver_diaphragm_joins) : p for p in range(len(increments))}
            for future in concurrent.futures.as_completed(future_index):
                p = future_index[future]
                deriv = future.result()
                momentums[p] = momentums[p]*MOMENTUM_DECAY + (1.-MOMENTUM_DECAY) * deriv
                variances[p] = variances[p]*VARIANCE_DECAY + (1.-VARIANCE_DECAY) * deriv * deriv
                print(f"param: {p}, deriv: {deriv}")

        # total_range = len(increments)
        # thread_length = total_range // (NUM_THREADS - 1)
        # lengths = list(range(0, total_range, thread_length)) + [total_range]

        # threads = []
        # for i in range(len(lengths)-1):
        #     T = threading.Thread(target=test_range, args=(lengths[i], lengths[i + 1], walls, unquantized_walls, diaphragms, prev_quantized_height, indices, increments, base))
        #     threads.append(T)
        # for T in threads:
        #     T.start()
        # for T in threads:
        #     T.join()

        solve_time = time.perf_counter() - start
        print(f"solve_time: {solve_time}")

        # print(momentums)
        # print(variances)

        corrected_momentums = momentums / (1. - MOMENTUM_DECAY ** t)
        corrected_variances = variances / (1. - VARIANCE_DECAY ** t)

        # print(corrected_momentums)
        # print(corrected_variances)
        #
        # print((corrected_momentums / (corrected_variances ** 0.5 + 1e-8)))
        #
        # print(ADJUST_SPEED / CONSTRAINT_SUBSTEPS)
        #
        # print((ADJUST_SPEED / CONSTRAINT_SUBSTEPS) * (corrected_momentums / (corrected_variances ** 0.5 + 1e-8)))

        movement = corrected_momentums / (corrected_variances ** 0.5 + 1e-8)

        movement *= ADJUST_SPEED / CONSTRAINT_SUBSTEPS

        print(movement)

        #exit()

        for i in range(int(CONSTRAINT_SUBSTEPS)):
            for p in range(len(indices)):
                if indices[p][0] == 0:
                    unquantized_walls[indices[p][1]][indices[p][2]] += movement[p]
                else:
                    diaphragms[indices[p][1]][indices[p][2]] += movement[p]
            walls, unquantized_walls, diaphragms, prev_quantized_height = be.solver_constraints(walls, unquantized_walls, diaphragms, prev_quantized_height)
        be.walls, be.unquantized_walls, be.diaphragms, be.prev_quantized_height = walls, unquantized_walls, diaphragms, prev_quantized_height

        t += 1
