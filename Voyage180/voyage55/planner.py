"""Choose a rigid origin per block using only the original world-space tracks."""

from pathlib import Path
import os
import numpy as np

FPS = 60
SHOTS = {3: 1, 19: 2, 52: 3, 120: 4, 153: 5, 175: 6}
ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "work/B54"


def size(d):
    x, y, z = np.moveaxis((d["xyz"] - d["eye"]) @ d["view"].T, 2, 0)
    sz = d["sz"]
    f = float(d["f"])
    visible = (z + sz > d["near"]) & (np.abs(x) < z * 0.676 / f + sz) & (np.abs(y) < z * 0.285 / f + sz)
    return np.where(visible, f * 1920 * sz / np.maximum(z, 1), 0)


def block(data, relative=True):
    span = np.maximum.reduce([size(d) for d in data])
    gi = np.argwhere(span > 0)
    g, i = gi.T
    lod = 4 - np.searchsorted([16, 56, 142, 350], span[g, i], side="left")
    xyz = np.stack([d["xyz"][g, i] for d in data])
    eye = np.stack([d["eye"] for d in data])
    rot = np.stack([d["rot"] for d in data])
    hero = int(data[0]["hero"])
    delta = xyz - xyz[0]
    still = np.max(abs(delta), axis=(0, 2)) < 1e-7
    rotating = (g == hero) & (np.max(abs(rot - rot[0]), axis=(0, 2, 3))[i] > 1e-9)
    shift = np.zeros_like(eye)
    pivot = None
    best = 0
    # Moving the origin makes other stationary instances move. Require a net
    # reduction in full-detail moving ships, including the previous static set.
    if relative:
        for q in np.flatnonzero((lod == 0) & ~still & ~rotating):
            common = np.max(abs(delta - delta[:, q : q + 1]), axis=(0, 2)) < 1e-7
            savings = int(
                np.sum(common & (lod == 0) & ~rotating) - np.sum(still & (lod == 0) & ~rotating)
            )
            if savings >= 2 and savings > best:
                best = savings
                shift = delta[:, q].copy()
                pivot = gi[q].tolist()
    coords = xyz - shift[:, None, :]
    frozen = np.max(abs(coords - coords[0]), axis=(0, 2)) < 1e-7
    coords[:, frozen] = coords[0, frozen]
    camera = eye - shift
    err = float(np.max(abs((xyz - eye[:, None, :]) - (coords - camera[:, None, :]))))
    assert err < 1e-6
    info = dict(
        second=round(float(data[0]["sec"])),
        ships=len(gi),
        levels=np.bincount(lod, minlength=5).tolist(),
        pivot=pivot,
        staticBefore=int((still & ~rotating).sum()),
        staticAfter=int((frozen & ~rotating).sum()),
        savedHigh=best,
        rotations=int(rotating.sum()),
        maxError=err,
    )
    return info, gi, lod, coords, camera, frozen, rotating


def read_block(second):
    folder = Path(os.environ["B54_LAYERS"])
    data = []
    for k in range(FPS):
        with np.load(folder / f"{second}-{k:02}.npz") as f:
            data.append(dict(f))
    return data, folder, str(second)
