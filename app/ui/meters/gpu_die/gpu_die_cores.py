# ---------------------------------------------------------- GPU picture: the chip die
# The iGPU and dGPU cards share one picture: a chip die with 16 shader cores inside the load ring.

GPU_CORE_ORDER = ((0, 1, 4, 7),
                  (3, 6, 10, 12),
                  (2, 5, 9, 11),
                  (8, 13, 14, 15))  # row by row: when each core lights up (0 first, 15 last)
GPU_CORES = tuple((col, row, GPU_CORE_ORDER[row][col]) for row in range(4) for col in range(4))
GPU_CORE_PITCH, GPU_CORE_SIZE = 12.0, 9.5  # distance between cores, and the size of one core
