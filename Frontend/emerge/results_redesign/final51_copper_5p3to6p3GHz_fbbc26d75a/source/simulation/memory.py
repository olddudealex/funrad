"""Optional PARDISO disk-backed factors for RAM-limited workstations.

Only linear-solver storage changes; geometry, basis and precision are retained.
Intel reference: https://www.intel.com/content/www/us/en/developer/articles/training/how-to-use-ooc-pardiso.html
"""
import ctypes
import os
from pathlib import Path


def configure_pardiso_ooc(routine, directory, memory_mb):
    from emerge._emerge.solver import EMSolver
    directory = Path(directory).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    os.environ['MKL_PARDISO_OOC_PATH'] = str(directory)
    os.environ['MKL_PARDISO_OOC_MAX_CORE_SIZE'] = str(int(memory_mb))
    os.environ['MKL_PARDISO_OOC_MAX_SWAP_SIZE'] = '0'
    backend = routine.solvers[EMSolver.PARDISO]
    backend.initialize()
    interface = backend.solver
    # Load MKL's defaults before overriding iparm[59]. iparm[0]=0 would
    # otherwise request defaults and ignore this explicit OOC choice.
    init = interface.libmkl.pardisoinit
    init.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int32), ctypes.c_void_p]
    init.restype = None
    matrix_type = ctypes.c_int32(3)  # EMerge's complex structurally symmetric system.
    init(interface.PT.ctypes.data, ctypes.byref(matrix_type), interface.IPARM.ctypes.data)
    interface.IPARM[0] = 1
    interface.IPARM[59] = 2
    return backend
