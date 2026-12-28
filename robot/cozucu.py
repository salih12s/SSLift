"""Linear statics of ten node tetrahedra with the PARDISO solver. One factorisation serves every load case.

cozucu.py JOB.npz OUT.npz      environment: pip install pypardiso scipy, kati.py calls it
JOB: xyz mm, tet (Gmsh order), loads (case, node, 3) N, gravity (case, 3) mm/s2, fixed (node, axis), young, nu, rho.
OUT per case: DISP, STRESS (xx yy zz xy yz zx, averaged at the nodes) and FORC (support forces).
"""

import gc
import os
import sys

import numpy as np
from pypardiso import PyPardisoSolver
from scipy.sparse import coo_matrix, csr_matrix, load_npz, save_npz

EDGES = ((0, 1), (1, 2), (0, 2), (0, 3), (2, 3), (1, 3))  # middle nodes 4 to 9
NEAR, FAR = 0.5854101966249685, 0.1381966011250105  # four point rule
POINTS = np.full((4, 4), FAR) + (NEAR - FAR) * np.eye(4)
BLOCK = 20000


def shape(l):
    return np.array([l[i] * (2 * l[i] - 1) for i in range(4)] + [4 * l[i] * l[j] for i, j in EDGES])


def slope(l):
    g = np.zeros((10, 4))
    g[range(4), range(4)] = 4 * l - 1
    for n, (i, j) in enumerate(EDGES, 4):
        g[n, i], g[n, j] = 4 * l[j], 4 * l[i]
    return g


def strain(x, l):
    """Strain matrices of elements with node places x (n, 10, 3) and the volume factor at one point."""
    g = slope(l)
    # Curved edges: the full Jacobian over the first three coordinates.
    local = g[:, :3] - g[:, 3:]
    jac = np.einsum("na,enk->eak", local, x)
    d = np.einsum("na,eka->enk", local, np.linalg.inv(jac))
    b = np.zeros((len(x), 6, 30))
    for row, (a, c) in enumerate(((0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (2, 0))):
        b[:, row, a::3] += d[:, :, c]
        if a != c:
            b[:, row, c::3] += d[:, :, a]
    return b, np.abs(np.linalg.det(jac)) / 6


def elasticity(young, nu):
    lam, mu = young * nu / (1 + nu) / (1 - 2 * nu), young / 2 / (1 + nu)
    c = np.diag([2 * mu] * 3 + [mu] * 3)
    c[:3, :3] += lam
    return c


def main(job, out):
    q = np.load(job)
    xyz, tet = q["xyz"], q["tet"]
    n, c = 3 * len(xyz), elasticity(float(q["young"]), float(q["nu"]))
    dof = (3 * tet[:, :, None] + np.arange(3)).reshape(len(tet), 30).astype(np.int32)
    upper = np.triu_indices(30)
    k, lump = csr_matrix((n, n)), np.zeros(len(xyz))
    for s in range(0, len(tet), BLOCK):
        e = slice(s, s + BLOCK)
        ke = 0
        for l in POINTS:
            b, vol = strain(xyz[tet[e]], l)
            ke = ke + np.einsum("eji,jk,ekl,e->eil", b, c, b, vol / 4, optimize=True)
            np.add.at(lump, tet[e], np.outer(vol / 4, shape(l)))
        i, j = dof[e][:, upper[0]], dof[e][:, upper[1]]
        k = k + coo_matrix((ke[:, upper[0], upper[1]].ravel(), (np.minimum(i, j).ravel(), np.maximum(i, j).ravel())), (n, n)).tocsr()
    k.sort_indices()
    f = q["loads"] + float(q["rho"]) * lump[None, :, None] * q["gravity"][:, None, :]
    f = f.reshape(len(f), n).T
    free = np.ones(n, bool)
    free[3 * q["fixed"][:, 0] + q["fixed"][:, 1]] = False
    # The factors of the big frame model need 10 GB. Everything else waits on the disk meanwhile.
    keep = f"{out}.tmp.npz"
    save_npz(keep, k, compressed=False)
    k = k[free][:, free]
    k.sort_indices()
    gc.collect()
    solver = PyPardisoSolver(mtype=2)  # symmetric, positive definite, upper half
    x = solver.solve(k, np.asfortranarray(f[free])).reshape(-1, f.shape[1])
    solver.free_memory(everything=True)
    k = load_npz(keep)
    os.remove(keep)
    u = np.zeros_like(f)
    u[free] = x
    force = k @ u + k.T @ u - k.diagonal()[:, None] * u - f
    left = np.abs(force[free]).max() / np.abs(f).max()
    # Straight line through the four points out to the corners, middle nodes in between, then the
    # plain average over the elements at a node. CalculiX does the same.
    spread = np.linalg.inv(POINTS)
    many = np.bincount(tet.ravel(), minlength=len(xyz))[:, None]
    stress = np.zeros((f.shape[1], len(xyz), 6))
    for s in range(0, len(tet), BLOCK):
        t = tet[s : s + BLOCK]
        ue = u[dof[s : s + BLOCK]]
        at = np.array([np.einsum("ij,ejk,ekm->eim", c, strain(xyz[t], l)[0], ue, optimize=True) for l in POINTS])
        corner = np.einsum("cp,peim->ceim", spread, at)
        node = np.concatenate([corner, [(corner[i] + corner[j]) / 2 for i, j in EDGES]])
        for m in range(f.shape[1]):
            np.add.at(stress[m], t.T, node[..., m])
    stress /= many
    np.savez(out, DISP=u.T.reshape(-1, len(xyz), 3), STRESS=stress, FORC=force.T.reshape(-1, len(xyz), 3), residual=left)
    print(f"{len(xyz)} nodes, {len(tet)} elements, residual {left:.1e}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
