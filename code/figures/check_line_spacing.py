"""Machine check of the hand readings: do the light/dark bands of the text rows on both sides of the break run on one level?

For each side that has line pairs, the row profile (vertical contrast of the wedges, 3 cm wide strip along the
break, 0.35 cm away from the edge) of the right piece is compared with that of the left piece, for every shift within half a line and
every scale ratio 0.80-1.25. Printed: ratio and shift found by hand, and the best ones found by the machine.
"""
from fit_placements import *

S = 100


def profile(k, view, rot, edge):
    im, m = cut_face(FR[k], view, rot, S)
    g = np.asarray(im).astype(float).mean(2)
    w = nd.gaussian_filter(m.astype(float), 12) + 1e-3
    lo = nd.gaussian_filter(g * m, 12) / w
    e = np.abs(nd.gaussian_filter1d((g - lo) / np.maximum(lo, 18), 1., axis=0, order=1))
    inner = nd.binary_erosion(m, iterations=9)
    p = np.full(m.shape[0], np.nan)
    for y in np.where(inner.any(1))[0]:
        x = np.where(inner[y])[0]
        a, b = (x[-1] - 300, x[-1] - 25) if edge == "right" else (x[0] + 25, x[0] + 300)
        z = e[y, max(0, a):b][inner[y, max(0, a):b]]
        if len(z) > 40:
            p[y] = z.mean()
    ok = ~np.isnan(p)
    q = np.where(ok, p, np.nanmean(p))
    q = nd.gaussian_filter1d(q, 4)
    q = (q - nd.gaussian_filter1d(q, 24)) / (nd.gaussian_filter1d(q, 24) + 1e-6)
    q[~ok] = np.nan
    return q


if __name__ == "__main__":
    same = total = 0
    for no, date, P, view, rot, scale, rel, info, *_ in main():
        for side in ("front", "back"):
            if side not in info:
                continue
            L, R = P[0], P[1]
            p = info[side]["p"]
            a, b = profile(L, view[side, L], rot[side, L], "right"), profile(R, view[side, R], rot[side, R], "left")
            yl = np.array([q[2] for q in p]); yr = np.array([q[3] for q in p])
            k0, c0 = np.polyfit(yr, yl, 1)
            zs = np.arange(yr.min() - .2, yr.max() + .2, .01); mid = zs.mean(); lm = k0 * mid + c0
            best = []
            for k in np.arange(.8, 1.2501, .01):
                for d in np.arange(-.24, .2401, .01):
                    yy = lm + d + k * (zs - mid)
                    i = np.round((yy + MARGIN) * S).astype(int); j = np.round((zs + MARGIN) * S).astype(int)
                    ok = (i >= 0) & (i < len(a)) & (j >= 0) & (j < len(b))
                    u, v = a[i[ok]], b[j[ok]]; z = ~np.isnan(u) & ~np.isnan(v)
                    if z.sum() > 100:
                        best.append((np.corrcoef(u[z], v[z])[0, 1], k, d))
            best.sort(reverse=True)
            at = [r for r in best if abs(r[1] - k0) < .006 and abs(r[2]) < .006]
            total += 1; same += abs(best[0][1] - k0) <= .05 and abs(best[0][2]) <= .10
            print(f"{no:2d} {side:5s} {L} | {R}: hand ratio {k0:.3f}; machine ratio {best[0][1]:.2f}, shift {best[0][2]:+.2f} cm, r = {best[0][0]:.2f} (at the hand reading r = {at[0][0] if at else float('nan'):.2f}); next {[(round(r[0],2),round(r[1],2),round(r[2],2)) for r in best[15:60:15]]}", flush=True)
    print(f"machine optimum within 0.05 in ratio and 0.10 cm in height of the hand reading: {same} of {total} sides")
