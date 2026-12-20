"""Small printable ornaments for the finale chapel: fish-scale shingles and friends."""
import math

import numpy as np
import trimesh


def fish_scales(origin, u_axis, v_axis, normal, u_range, length, width, course, t0, t1,
                embed=.3, min_tip=0.0):
    """Rounded shingles on a plane, laid in rows from its top edge down to `length`.

    `v_axis` points down the face and `normal` out of it. Each shingle thickens
    from t0 at its tail to t1 at its rounded tip, so every row casts a small step
    over the row below. Rows alternate by half a shingle. Rows with a tip above
    `min_tip` are left out."""
    origin, u_axis, v_axis, normal = (np.asarray(a, float) for a in (origin, u_axis, v_axis, normal))
    radius = width / 2
    tail = 1.6 * course
    if tail <= radius:
        raise ValueError("Shingle course is too short for its width")
    tiles = []
    row = 0
    tip = length
    while tip > min_tip:
        offset = width / 2 if row % 2 else 0
        top = tip - tail
        outline = [(-radius, top)] + [
            (radius * math.cos(a), tip - radius + radius * math.sin(a))
            for a in np.linspace(0, math.pi, 9)
        ] + [(radius, top)]
        u = u_range[0] - width + offset
        while u < u_range[1] + width:
            points = []
            for du, v in outline:
                where = origin + (u + du) * u_axis + v * v_axis
                thick = t0 + (t1 - t0) * (v - top) / tail
                points.extend((where - embed * normal, where + thick * normal))
            tiles.append(trimesh.convex.convex_hull(points))
            u += width
        tip -= course
        row += 1
    return tiles
