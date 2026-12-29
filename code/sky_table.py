# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
"""Step a. Sky over Babylon for every evening and morning, 721-41 BC (Julian calendar),
plus month beginnings from a first-visibility criterion for the lunar crescent.
Positions: pyswisseph with the built-in Moshier model (no ephemeris files needed).
Output: output/sky.npz
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
import time
from multiprocessing import Pool

import numpy as np
import swisseph as swe

from common import THREADS, out

LAT, LON = 32.55, 44.42          # Babylon
Y0, Y1 = -720, -40               # astronomical years (= 721 BC .. 41 BC)
J0 = int(swe.julday(Y0, 1, 1, 12.0, swe.JUL_CAL))
J1 = int(swe.julday(Y1, 1, 1, 12.0, swe.JUL_CAL))
BODIES = [swe.SUN, swe.MOON, swe.MERCURY, swe.VENUS, swe.MARS, swe.JUPITER, swe.SATURN]


def alt(jd, lon, lat):
    x = swe.azalt(jd, swe.ECL2HOR, (LON, LAT, 0), 0, 0, (lon, lat, 1))
    return x[0], x[1]


def sun_events(jd_noon):
    """(sunset, sunrise) Julian days for the day starting at jd_noon."""
    res = []
    base = jd_noon - LON / 360
    for sgn in (1, -1):
        t = base + (0.25 if sgn == 1 else 0.75)
        for _ in range(2):
            x = swe.calc_ut(t, swe.SUN, swe.FLG_MOSEPH | swe.FLG_EQUATORIAL)[0]
            d = np.radians(x[1])
            f = np.radians(LAT)
            H = np.degrees(np.arccos((np.sin(np.radians(-0.83)) - np.sin(f) * np.sin(d)) / (np.cos(f) * np.cos(d))))
            lst = (swe.sidtime(t) * 15 + LON) % 360
            ha = (lst - x[0] + 180) % 360 - 180
            want = H if sgn == 1 else -H
            t += ((want - ha + 180) % 360 - 180) / 360.98565
        res.append(t)
    return res


def block(rng_):
    """A[night, evening/morning, body, (ecl. longitude, latitude, speed)], S[night, (set, rise)]."""
    A = np.zeros((rng_[1] - rng_[0], 2, 7, 3), np.float32)
    S = np.zeros((rng_[1] - rng_[0], 2))
    for i, j in enumerate(range(*rng_)):
        ss, sr = sun_events(float(j))
        S[i] = ss, sr
        for t, jd in ((0, ss + 1.2 / 24), (1, sr - 1.2 / 24)):
            for b, B in enumerate(BODIES):
                x = swe.calc_ut(jd, B, swe.FLG_MOSEPH | swe.FLG_SPEED)[0]
                if B == swe.MOON:
                    x2 = swe.calc_ut(jd, B, swe.FLG_MOSEPH | swe.FLG_SPEED | swe.FLG_TOPOCTR)[0]
                    A[i, t, b] = x2[0], x2[1], x[3]
                else:
                    A[i, t, b] = x[0], x[1], x[3]
    return A, S


def init():
    swe.set_topo(LON, LAT, 30)


def main():
    t0 = time.time()
    init()
    n = 16 * 8
    ed = np.linspace(J0, J1, n + 1).astype(int)
    with Pool(THREADS, initializer=init) as p:
        Z = p.map(block, [(ed[i], ed[i + 1]) for i in range(n)], chunksize=1)
    A = np.concatenate([z[0] for z in Z])
    S = np.concatenate([z[1] for z in Z])
    # month beginnings: first evening after conjunction on which the crescent is visible
    ms = []
    N = len(A)
    el = (A[:, 0, 1, 0] - A[:, 0, 0, 0] + 180) % 360 - 180
    i = 1
    while i < N - 40:
        if el[i - 1] < 0 <= el[i]:
            for d in range(0, 5):
                q = i + d
                jd = S[q, 0]
                s = swe.calc_ut(jd, swe.SUN, swe.FLG_MOSEPH)[0]
                m = swe.calc_ut(jd, swe.MOON, swe.FLG_MOSEPH | swe.FLG_TOPOCTR)[0]
                a1, h1 = alt(jd, s[0], s[1])
                a2, h2 = alt(jd, m[0], m[1])
                daz = abs((a1 - a2 + 180) % 360 - 180)
                arcv = h2 - h1
                need = 10.3743 - 0.0137 * daz - 0.0097 * daz * daz
                if arcv > need:
                    ms.append((q, arcv - need))
                    break
            i += 25
        else:
            i += 1
    ms = np.array(ms)
    np.savez(out('sky.npz'), A=A, S=S, ms=ms, J0=J0)
    print(f'sky table: {len(A)} days, {len(ms)} month beginnings, {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
