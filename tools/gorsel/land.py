from lib import *
import lib
HERE = os.path.dirname(os.path.abspath(__file__))
def L(): return lib.T

def mesh_np(mat, V, F, smooth=False, name='m'):
    me = bpy.data.meshes.new(name); k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f4').ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype('i4').ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype='i4'))
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(F), dtype=bool))
    me.update(calc_edges=True); me.materials.append(lib.M(mat) if isinstance(mat, str) else mat)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def fbm(X, Y, sc, seed, oct=6, ridged=False, gain=.5):
    """gradyan gürültüsü"""
    out = np.zeros_like(X); amp = 1.0; tot = 0
    for o in range(oct):
        u = X * sc * 2 ** o + seed * 17.3 + o * 5.7; v = Y * sc * 2 ** o + seed * 9.1 + o * 3.3
        i, j = np.floor(u).astype('i8'), np.floor(v).astype('i8'); a, b = u - i, v - j
        def g(p, q):
            h = (p * 374761393 + q * 668265263 + int(seed * 100) * 69069 + o * 1013) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h ^= h >> 16
            t = (h & 0xffff) / 65536 * 2 * np.pi; return np.cos(t), np.sin(t)
        def d(p, q, x, y): c, s = g(p, q); return c * x + s * y
        f = lambda t: t * t * t * (t * (t * 6 - 15) + 10); fa, fb = f(a), f(b)
        n = (d(i, j, a, b) * (1 - fa) + d(i + 1, j, a - 1, b) * fa) * (1 - fb) + (d(i, j + 1, a, b - 1) * (1 - fa) + d(i + 1, j + 1, a - 1, b - 1) * fa) * fb
        n = n * 1.5; out += amp * ((1 - np.abs(n) * 2) if ridged else n); tot += amp; amp *= gain
    return out / tot

def erode(h, seed=1, batches=26, per=2600, life=42):
    """Yağmur damlası erozyonu: vadiler ve sırtlar doğal akış yollarına oturur"""
    N = h.shape[0]; rng = np.random.default_rng(seed); h = h.copy().astype('f8')
    for _ in range(batches):
        x = rng.uniform(2, N - 3, per); y = rng.uniform(2, N - 3, per); dx = np.zeros(per); dy = np.zeros(per); sp = np.ones(per); wa = np.ones(per); se = np.zeros(per)
        for _s in range(life):
            i = x.astype(int); j = y.astype(int); u = x - i; v = y - j
            a, b, c, d = h[j, i], h[j, i + 1], h[j + 1, i], h[j + 1, i + 1]
            gx = (b - a) * (1 - v) + (d - c) * v; gy = (c - a) * (1 - u) + (d - b) * u; z = a * (1 - u) * (1 - v) + b * u * (1 - v) + c * (1 - u) * v + d * u * v
            dx = dx * .08 - gx * .92; dy = dy * .08 - gy * .92; l = np.hypot(dx, dy) + 1e-9; dx /= l; dy /= l
            nx = np.clip(x + dx, 1, N - 2.01); ny = np.clip(y + dy, 1, N - 2.01); I = nx.astype(int); J = ny.astype(int); U = nx - I; V = ny - J
            z2 = h[J, I] * (1 - U) * (1 - V) + h[J, I + 1] * U * (1 - V) + h[J + 1, I] * (1 - U) * V + h[J + 1, I + 1] * U * V; dh = z2 - z
            cap = np.maximum(-dh, .0004) * sp * wa * 6
            dep = np.where(dh > 0, np.minimum(dh, se), np.maximum(0, (se - cap) * .3)); er = np.where(dh > 0, 0, np.maximum(0, np.minimum((cap - se) * .28, -dh)))
            ch = np.where((dh > 0) | (se > cap), dep, -er)
            for J0, I0, w in ((j, i, (1 - u) * (1 - v)), (j, i + 1, u * (1 - v)), (j + 1, i, (1 - u) * v), (j + 1, i + 1, u * v)): np.add.at(h, (J0, I0), ch * w)
            se = se - ch; sp = np.sqrt(np.maximum(0, sp * sp - dh * 4)); wa *= .985; x, y = nx, ny
    k = h.copy(); k[1:-1, 1:-1] = (h[1:-1, 1:-1] * 4 + h[:-2, 1:-1] + h[2:, 1:-1] + h[1:-1, :-2] + h[1:-1, 2:]) / 8
    return k

def heights(key, fn):
    p = os.path.join(HERE, 'cache_' + key + '.npy')
    if os.path.exists(p): return np.load(p)
    h = fn(); np.save(p, h); return h

def peak_h(seed, N=300, H=1.08, plateau=0.0):
    t = np.linspace(-1, 1, N); X, Y = np.meshgrid(t, t)
    wx = X + fbm(X, Y, 1.1, seed) * (.30 if plateau else .55); wy = Y + fbm(X, Y, 1.1, seed + 5) * (.30 if plateau else .55)
    r = np.hypot(wx, wy); r0 = np.hypot(X, Y)
    rid = fbm(X, Y, 1.7, seed + 9, 6, True); fall = np.clip(1 - r / .98, 0, 1)
    if plateau:
        s = np.clip((r - plateau) / (.92 - plateau), 0, 1); c = (1 - s) ** 1.15
        h = c * (.80 + .20 * rid * (s > 0)) + .05 * fbm(X, Y, 5, seed) * (s > .02) * (1 - s)
        cl = np.floor(h * 5 + fbm(X, Y, 3, seed + 3) * .8) / 5; h = h * .72 + np.clip(cl, 0, 1) * .28 * (h > .03)
    else:
        s2 = np.hypot(wx - .30 * math.cos(seed * 2.4), wy - .22 * math.sin(seed * 2.4)); f2 = np.clip(1 - s2 / .6, 0, 1); an = np.arctan2(wy, wx); sp = 1 - np.abs(np.sin(an * 2.5 + seed + r * 1.6)) ** .8
        h = fall ** 1.75 * (.80 + .35 * rid) + (sp * .20 + rid * .16) * np.clip(1 - r0, 0, 1) * np.clip(r * 2.2, 0, 1) + f2 ** 1.6 * .34 * (1 - fall * .5)
    edge = np.clip((1 - r0 * (1 + .25 * fbm(X, Y, 1.6, seed + 2))) / .40, 0, 1); h = np.clip(h, 0, None) * edge * edge * (3 - 2 * edge)
    h = erode(h / h.max(), seed, 30 if not plateau else 14); h /= h.max()
    if plateau: m = 1 - np.clip((r0 - plateau * .82) / .12, 0, 1); m = m * m * (3 - 2 * m); h = h * (1 - m) + .93 * m
    return h * H

def terrain(h, R, mat, cx=0, cy=0, z=-.012):
    N = h.shape[0]; t = np.linspace(-R, R, N); X, Y = np.meshgrid(t + cx, t + cy); V = np.stack([X, Y, h + z], -1).reshape(-1, 3)
    i = np.arange((N - 1) * N).reshape(N - 1, N)[:, :-1].ravel(); F = np.stack([i, i + 1, i + N + 1, i + N], -1)
    keep = h.ravel()[F].max(1) > .004; return mesh_np(mat, V, F[keep], True, 'terrain')

def zat(h, R, x, y):
    N = h.shape[0]; g = lambda v: min(N - 1, max(0, int((v / R + 1) / 2 * (N - 1)))); return float(h[g(y), g(x)])

def cards(mat, P, Nn, s, rng, flat=.6, long=1.0):
    n = len(P); N2 = Nn + rng.normal(0, flat, (n, 3)); N2 /= np.linalg.norm(N2, axis=1, keepdims=True) + 1e-9
    a = np.cross(N2, rng.normal(0, 1, (n, 3))); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9; b = np.cross(N2, a); s = np.broadcast_to(s, (n,))[:, None]
    q = [P - a * s * long, P - b * s * .5, P + a * s * long, P + b * s * .5]; V = np.stack(q, 1).reshape(-1, 3); return mesh_np(mat, V, np.arange(n * 4).reshape(n, 4), name='leaf')

def trunk(pts, r0, r1, mat='bark', n=7):
    V = []; F = []
    for k, p in enumerate(pts):
        r = r0 + (r1 - r0) * k / (len(pts) - 1)
        for i in range(n): a = 2 * math.pi * i / n; V.append((p[0] + math.cos(a) * r, p[1] + math.sin(a) * r, p[2]))
    for k in range(len(pts) - 1):
        for i in range(n): j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    mesh_np(mat, np.array(V), np.array(F), True, 'trunk')

def oak(x, y, h, seed, z=0):
    rng = np.random.default_rng(seed); trunk([(x, y, z - .01), (x + h * .03, y, z + h * .25), (x - h * .02, y, z + h * .5)], h * .055, h * .03)
    P = []; Nn = []
    for i in range(11):
        a = rng.uniform(0, 6.28); d = rng.uniform(0, .30) * h; c = np.array([x + math.cos(a) * d, y + math.sin(a) * d, z + h * rng.uniform(.42, .80) - d * .35]); r = h * rng.uniform(.15, .25); m = 330
        v = rng.normal(0, 1, (m, 3)); v[:, 2] += .25; v /= np.linalg.norm(v, axis=1, keepdims=True); P.append(c + v * r * rng.uniform(.75, 1.06, (m, 1)) * [1, 1, .82]); Nn.append(v)
    cards('leaf', np.concatenate(P), np.concatenate(Nn), h * .034, rng, .55)

def pine(x, y, h, seed, z=0, mat='pine'):
    rng = np.random.default_rng(seed); trunk([(x, y, z - .01), (x, y, z + h * .9)], h * .035, h * .008); P = []; Nn = []
    for i in range(9):
        t = i / 8; zz = z + h * (.16 + .80 * t); r = h * .27 * (1 - t) ** .85 + h * .015; m = int(420 * (1 - t) + 50); a = rng.uniform(0, 6.283, m); lob = .78 + .22 * np.cos(a * 7 + i * 1.7); d = np.sqrt(rng.uniform(.04, 1, m)) * r * lob
        P.append(np.stack([x + np.cos(a) * d, y + np.sin(a) * d, zz - d * .55 + rng.normal(0, h * .008, m)], -1)); Nn.append(np.stack([np.cos(a) * .5, np.sin(a) * .5, np.full(m, 1.0)], -1))
    cards(mat, np.concatenate(P), np.concatenate(Nn), h * .032, rng, .35, long=1.5)

def palm(x, y, h, seed, z=0):
    rng = np.random.default_rng(seed); lx, ly = rng.uniform(-.14, .14, 2) * h; trunk([(x + lx * t * t, y + ly * t * t, z + h * .8 * t - .01) for t in np.linspace(0, 1, 7)], h * .035, h * .02); tx, ty, tz = x + lx, y + ly, z + h * .79; V = []
    for i in range(15):
        a = i * 2.4 + rng.uniform(-.2, .2); up = rng.uniform(.0, .55); Lr = h * rng.uniform(.34, .44); d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0])
        for t in np.linspace(.08, 1, 15):
            p = np.array([tx, ty, tz]) + d * Lr * t; p[2] += Lr * (up * t * 1.4 - 1.05 * t * t); w = Lr * .24 * math.sin(math.pi * min(1, t * .85 + .12))
            for sg in (-1, 1): q = p + s * sg * w + d * w * .55; q[2] -= w * .45; V += [p - d * Lr * .022, p + d * Lr * .022, q]
    V = np.array(V); mesh_np('palm', V, np.arange(len(V)).reshape(-1, 3), name='palm')

def stones(P, S, seed, mat='rock2'):
    rng = np.random.default_rng(seed)
    for p, s in zip(P, S):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=(0, 0, 0)); o = bpy.context.object; k = rng.uniform(0, 99)
        for v in o.data.vertices: n = mn.fractal(v.co * 1.4 + Vector((k, k, k)), 1, 2, 4) * .5; c = v.co * (1 + n * .5); v.co = Vector((c.x * s, c.y * s * .85, c.z * s * .65))
        o.location = (p[0], p[1], s * .15 + (p[2] if len(p) > 2 else 0)); o.rotation_euler[2] = k; o.data.materials.append(lib.M(mat))
        for f in o.data.polygons: f.use_smooth = True

def ground_cover(x0, x1, y0, y1, dens, seed):
    T = L(); rng = np.random.default_rng(seed); A = (x1 - x0) * (y1 - y0); kis = T['snow'] > 0; col = T is THEMES['col']
    n = int(A * dens * (.03 if kis else .10 if col else 1)); P = np.stack([rng.uniform(x0, x1, n), rng.uniform(y0, y1, n), np.zeros(n)], -1)
    f = fbm(P[:, 0], P[:, 1], .9, 3, 4); P = P[f > rng.uniform(-.55, .25, n)]
    n = len(P); h = rng.uniform(.018, .045, n); a = rng.uniform(0, 6.283, n); w = .0045; d = np.stack([np.cos(a) * w, np.sin(a) * w, np.zeros(n)], -1); tip = P + np.stack([rng.normal(0, .014, n), rng.normal(0, .014, n), h], -1)
    mesh_np('grass', np.stack([P - d, P + d, tip], 1).reshape(-1, 3), np.arange(n * 3).reshape(n, 3), name='grass')

def _grass():
    m, k = newmat('grass'); r = k.n('NewGeometry').outputs['Random Per Island']; a, b, d = L()['g']
    if L()['snow'] or L() is THEMES['col']: a, b = (.20, .17, .07), (.32, .25, .10)
    c = k.mix(r, tuple(v * .8 for v in a), tuple(min(1, v * 1.45) for v in b)); n = k.noise(.9, 5); c = k.mix(k.ramp(n, .4, .65, 0, .6), c, tuple(v * .8 for v in d))
    d1 = k.n('BsdfPrincipled', {'Base Color': c, 'Roughness': .7, 'Specular IOR Level': .2}); t = k.n('BsdfTranslucent', {'Color': c}); k.t.links.new(k.n('MixShader', {0: .35, 1: d1, 2: t}).outputs[0], k.out.inputs[0]); return m
def _rock2(): return rockmat('rock2', fade=False, snowline=.02 if L()['snow'] else 9)
def _water():
    m, k = newmat('water'); w = L()['water']; n = k.noise(9, 4, .5, dist=.4); n2 = k.noise(30, 3, .5)
    at = k.n('Attribute', attribute_name='depth').outputs['Fac']; big = k.noise(1.6, 4); dp = k.math('ADD', at, k.math('MULTIPLY', k.math('SUBTRACT', big, .5), .35))
    c = k.mix(k.ramp(dp, .0, .55), tuple(min(1, v * 2.4 + .02) for v in w), w); c = k.mix(k.ramp(dp, .5, 1.1), c, tuple(v * .4 for v in w))
    ins = {'Base Color': c, 'Roughness': .09, 'Specular IOR Level': .32, 'Normal': k.bump(k.math('ADD', n, k.math('MULTIPLY', n2, .45)), .035)}
    if L()['snow']:  # donmuş göl
        cr = k.n('TexVoronoi', {'Vector': k.pos(), 'Scale': 2.6}, feature='DISTANCE_TO_EDGE').outputs[0]; c = k.mix(k.ramp(k.noise(3, 6), .4, .62), (.10, .25, .33), (.42, .58, .66)); c = k.mix(k.ramp(cr, .0, .03, .8, 0), c, (.85, .92, .96)); c = k.mix(k.ramp(k.noise(2, 5), .52, .66), c, (.84, .89, .94)); ins.update({'Base Color': c, 'Roughness': .22})
    b = k.n('BsdfPrincipled', ins); k.t.links.new(b.outputs[0], k.out.inputs[0]); return m
def _shore():
    m, k = newmat('shore'); T = L(); x = k.xyz(); a, b, d = T['g']; n = k.noise(9, 8, .65); f = k.noise(70, 4, .7)
    sand = (.80, .85, .90) if T['snow'] else (.55, .38, .20) if T is THEMES['col'] else (.33, .26, .16); green = (.09, .15, .03) if T is THEMES['col'] else k.mix(k.ramp(n, .4, .65), tuple(v * .72 for v in a), tuple(v * .72 for v in b))
    h = k.math('ADD', x[2], k.math('MULTIPLY', k.math('SUBTRACT', n, .5), .05)); c = k.mix(k.ramp(h, -.045, -.008), tuple(v * .45 for v in sand), sand); c = k.mix(k.ramp(h, -.012, .008), c, green); c = k.mix(k.ramp(f, .5, .8, 0, .35), c, tuple(v * .5 for v in sand))
    at = k.n('Attribute', attribute_name='fade').outputs['Fac']; al = k.ramp(k.math('ADD', at, k.math('MULTIPLY', k.math('SUBTRACT', n, .5), .9)), .45, 1.0)
    k.finish(c, .9, k.bump(k.math('ADD', n, k.math('MULTIPLY', f, .3)), .03), alpha=al, spec=.2); return m
def _crag(): return rockmat('crag', snowline=None if L()['snow'] else 9, grass=1.0)
def _rockpk(): return rockmat('rockpk', snowline=.42 if not L()['snow'] and L() is not THEMES['col'] else None)
EXTRA = {'crag': _crag, 'rockpk': _rockpk, 'grass': _grass, 'rock2': _rock2, 'water': _water, 'shore': _shore}
_M = lib.M
def M(name):
    if name in EXTRA:
        if name not in MATS: MATS[name] = EXTRA[name]()
        return MATS[name]
    return _M(name)
lib.M = M

def lake(cells):
    """cells: (satır, sütun) 0..1; merkez 2×2 bloğun ortası"""
    N = 260; R = 1.45; t = np.linspace(-R, R, N); X, Y = np.meshgrid(t, t); s = np.zeros_like(X)
    for r, c in cells: s += np.exp(-((X - (c - .5)) ** 2 + (Y + (r - .5)) ** 2) * 3.0)
    f = s + fbm(X, Y, 1.6, 4 + len(cells), 5) * .26 - .56
    if len(cells) == 4: f = f - np.clip(np.hypot(X * .96 + fbm(X, Y, .9, 9) * .3, Y) - .62, 0, 9) * 1.15
    sm = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
    Z = .012 * sm(-.3, -.1, f) - .13 * sm(-.09, .35, f); V = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange((N - 1) * N).reshape(N - 1, N)[:, :-1].ravel(); F = np.stack([i, i + 1, i + N + 1, i + N], -1)
    fv = f.ravel(); o = mesh_np('shore', V, F[fv[F].max(1) > -.36], True); at = o.data.attributes.new('fade', 'FLOAT', 'POINT'); at.data.foreach_set('value', sm(-.34, -.05, fv).astype('f4'))
    W = V.copy(); W[:, 2] = -.022; w = mesh_np('water', W, F[fv[F].max(1) > -.02], True); at = w.data.attributes.new('depth', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.clip(fv / .5, 0, 1).astype('f4'))
    rng = np.random.default_rng(7 + sum(r * 2 + c for r, c in cells)); band = np.argwhere((f > -.10) & (f < .01)); pick = band[rng.permutation(len(band))[:26]]
    stones([(t[b], t[a], Z[a, b]) for a, b in pick], rng.uniform(.012, .042, len(pick)), 3)
    if not L()['snow']:  # sazlık
        pick = band[rng.permutation(len(band))[:700]]; pick = pick[fbm(X, Y, 2.2, 31, 3)[pick[:, 0], pick[:, 1]] > .06]; n = len(pick) * 5; P = np.repeat(np.stack([t[pick[:, 1]], t[pick[:, 0]], Z[pick[:, 0], pick[:, 1]]], -1), 5, 0) + rng.normal(0, .012, (n, 3)) * [1, 1, 0]
        a = rng.uniform(0, 6.28, n); d = np.stack([np.cos(a), np.sin(a), 0 * a], -1) * .004; tip = P + np.stack([rng.normal(0, .02, n), rng.normal(0, .02, n), rng.uniform(.06, .14, n)], -1); mesh_np('leaf', np.stack([P - d, P + d, tip], 1).reshape(-1, 3), np.arange(n * 3).reshape(n, 3))
