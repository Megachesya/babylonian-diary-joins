"""Where the preserved writing ends at the break, line by line (cm), and the sideways position that makes the writing meet.

Silhouettes alone are not enough: many pieces have lost their surface near the break, and the bare clay of
one piece runs on underneath the other.
"""
from fit_placements import *

S = 80


def edges(k, view, rot, ys, side):
    im, m = cut_face(FR[k], view, rot, S)
    g = np.asarray(im).astype(float).mean(2)
    w = nd.gaussian_filter(m.astype(float), 10) + 1e-3
    lo = nd.gaussian_filter(g * m, 10) / w
    e = np.abs(nd.gaussian_filter1d((g - lo) / np.maximum(lo, 18), 1., axis=1, order=1)) + np.abs(nd.gaussian_filter1d((g - lo) / np.maximum(lo, 18), 1., axis=0, order=1))
    e[~nd.binary_erosion(m, iterations=6)] = 0
    out = []
    for y in ys:
        c = int((y + MARGIN) * S)
        z = nd.gaussian_filter1d(e[max(0, c - 13):c + 14].mean(0), 5)
        t = .55 * np.percentile(z[z > 0], 70) if (z > 0).any() else 1
        x = np.where(z > t)[0]
        # the edge must be backed by 0.6 cm of mostly written surface
        x = [v for v in x if ((z[max(0, v - 48):v] > t).mean() if side == "right" else (z[v:v + 48] > t).mean()) > .6]
        out.append(((x[-1] if side == "right" else x[0]) / S - MARGIN) if len(x) else np.nan)
    return np.array(out)


if __name__ == "__main__":
    import fit_placements
    if len(sys.argv) > 1:
        fit_placements.J[:] = [j for j in J if str(j[0]) in sys.argv[1:]]
    for no, date, P, view, rot, scale, rel, info, *_ in main():
        for side in ("front", "back"):
            if side not in info:
                continue
            L, R = P[0], P[1]
            p = [q for q in info[side]["p"] if q[0][0] != "R"]
            a = scale[L] * edges(L, view[side, L], rot[side, L], [q[2] for q in p], "right")
            b = scale[R] * edges(R, view[side, R], rot[side, R], [q[3] for q in p], "left")
            d = a - b
            o = np.sort(d[~np.isnan(d)])[::-1]
            print(f"{no:2d} {side} {L}|{R} contour x {rel[L, R, side][0]:.2f}; writing meets at x = {[round(float(v), 2) for v in o[:4]]} median {np.nanmedian(d):.2f}\n     " +
                  " ".join(f"{q[0]}|{q[1]}:{u:.1f}/{v:.1f}={u - v:.1f}" for q, u, v in zip(p, a, b)), flush=True)
