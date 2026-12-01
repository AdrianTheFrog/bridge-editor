import bridgeeditor as be
import bridge_analysis as ba
import threading
import time
import numpy as np
from copy import deepcopy
import concurrent.futures

PARAM_TEST_INCREMENT_YZ = 0.01
PARAM_TEST_INCREMENT_X = 1

ADJUST_SPEED = .05

CONSTRAINT_SUBSTEPS = 100.
PRE_CONSTRAINT_STEPS = 10

NUM_THREADS = 15

# https://www.geeksforgeeks.org/deep-learning/adam-optimizer/
#optimizer
MOMENTUM_DECAY = 0.9
VARIANCE_DECAY = 0.999

np.set_printoptions(linewidth=230)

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

#lowest factor of safety of a design after one pass of the constraints
def constrained_strength(walls, unquantized_walls, diaphragms, prev_quantized_height, all_glue_before, diaphragm_joins):
    walls, unquantized_walls, diaphragms, prev_quantized_height = be.solver_constraints(walls, unquantized_walls, diaphragms, prev_quantized_height, all_glue_before, diaphragm_joins)
    lowest = ba.solve_case(walls, diaphragms, "Load Case 2 later passes", all_glue_before)
    return lowest[min(lowest, key=lowest.get)]

#base has to come from constrained_strength on the unchanged design (not from the design as it stands), so that the only difference between the two is the nudged parameter
def test(p, walls, unquantized_walls, diaphragms, prev_quantized_height, indices, increments, base, all_glue_before, diaphragm_joins):
    wallsBefore, unquantized_wallsBefore, diaphragmsBefore, prev_quantized_heightBefore = deepcopy(walls), deepcopy(unquantized_walls), deepcopy(diaphragms), prev_quantized_height
    if indices[p][0] == 0:
        unquantized_wallsBefore[indices[p][1]][indices[p][2]] += increments[p]
    else:
        diaphragmsBefore[indices[p][1]][indices[p][2]] += increments[p]
    new = constrained_strength(wallsBefore, unquantized_wallsBefore, diaphragmsBefore, prev_quantized_heightBefore, all_glue_before, diaphragm_joins)
    return (new - base) / increments[p]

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

    #one pool of workers for the whole run: starting 15 processes (each importing the editor) every iteration is slow
    with concurrent.futures.ProcessPoolExecutor(max_workers=NUM_THREADS) as executor:
        while render.is_alive():

            for i in range(PRE_CONSTRAINT_STEPS):
                walls, unquantized_walls, diaphragms, prev_quantized_height = be.solver_constraints(walls, unquantized_walls, diaphragms, prev_quantized_height)

            lowest = ba.solve_case(walls, diaphragms, "Load Case 2 later passes", be.all_glue_before)
            history.append(lowest)
            base = lowest[min(lowest, key=lowest.get)]

            print("-"*100,"\n","base:",base)

            #start = time.perf_counter()

            #each test nudges one parameter and then runs the constraints once more. That extra pass moves the design slightly by itself,
            #so the derivatives are measured against the unchanged design put through the same pass, otherwise every parameter gets the same false slope
            test_base = constrained_strength(deepcopy(walls), deepcopy(unquantized_walls), deepcopy(diaphragms), prev_quantized_height, be.all_glue_before, be.solver_diaphragm_joins)

            future_index = {executor.submit(test, p, walls, unquantized_walls, diaphragms, prev_quantized_height, indices, increments, test_base, be.all_glue_before, be.solver_diaphragm_joins) : p for p in range(len(increments))}
            for future in concurrent.futures.as_completed(future_index):
                p = future_index[future]
                deriv = future.result()
                momentums[p] = momentums[p]*MOMENTUM_DECAY + (1.-MOMENTUM_DECAY) * deriv
                variances[p] = variances[p]*VARIANCE_DECAY + (1.-VARIANCE_DECAY) * deriv * deriv
                #print(f"param: {p}, deriv: {deriv}")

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

            #solve_time = time.perf_counter() - start
            #print(f"solve_time: {solve_time}")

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
