import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from halls import *
import lib
OUT = os.path.join(HERE, 'logo'); os.makedirs(OUT, exist_ok=True)
sin, cos, pi = math.sin, math.cos, math.pi
def setup():
    sc = reset('bahar'); bpy.data.objects.remove(bpy.data.objects['sun']); sc.render.film_transparent = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = .32
    n = Nodes.__new__(Nodes); n.t = sc.world.node_tree; n.t.nodes.clear(); out = n.t.nodes.new('ShaderNodeOutputWorld'); g = n.n('TexCoord').outputs['Generated']; x = n.n('SeparateXYZ', {0: g}).outputs
    d = n.math('ADD', n.math('MULTIPLY', x[0], -.55), n.math('MULTIPLY', x[1], .8)); c = n.mix(n.ramp(d, -.75, .7), (.10, .10, .13), (1.0, .86, .68)); c = n.mix(n.ramp(n.math('ABSOLUTE', n.math('SUBTRACT', d, .30)), .08, .13, 1, 0), c, (3.6, 3.2, 2.6)); c = n.mix(n.ramp(n.math('ABSOLUTE', n.math('SUBTRACT', d, .06)), .02, .05, 1, 0), c, (2.0, 1.75, 1.4)); c = n.mix(n.ramp(n.math('ABSOLUTE', n.math('ADD', d, .42)), .05, .12, 1, 0), c, (1.1, 1.05, 1.1))
    n.t.links.new(n.n('Background', {'Color': c, 'Strength': .75}).outputs[0], out.inputs[0])
    def area(loc, e, s, col): l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = s; l.color = col; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    area((-1.7, 2.2, 4.4), 190, 1.7, (1, .93, .8)); area((3, -2, 3), 26, 2.5, (.6, .35, .5))
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2; o = bpy.data.objects.new('c', c); o.location = (0, 0, 8); sc.collection.objects.link(o); sc.camera = o; sc.render.resolution_x = sc.render.resolution_y = 1024; return sc
def metal(name, col, rough=.17, dark=.35, m=1.0, coat=0, brick=0, sweep=.30):
    """parlak döküm metal: yüzey hafif bombeli sayılır, ışık bantları üzerinde kayar"""
    ma, k = newmat(name); g = k.n('NewGeometry').outputs; P = k.n('SeparateXYZ', {0: g['Position']}).outputs; n = k.noise(2.2, 3, .5); f = k.noise(60, 4, .6)
    ao = k.n('AmbientOcclusion', {'Distance': .10}).outputs['AO']
    t = k.n('CombineXYZ', {0: k.math('ADD', k.math('MULTIPLY', P[0], sweep), k.math('MULTIPLY', k.math('SUBTRACT', n, .5), .22)), 1: k.math('ADD', k.math('MULTIPLY', P[1], sweep), k.math('MULTIPLY', k.math('SUBTRACT', n, .5), -.22)), 2: 0.0}).outputs[0]
    N = k.n('VectorMath', {0: k.n('VectorMath', {0: g['Normal'], 1: t}, operation='ADD').outputs[0]}, operation='NORMALIZE').outputs[0]
    c = k.mix(k.ramp(P[1], -.75, .75), tuple(v * w for v, w in zip(col, (.82, .66, .50))), col); c = k.mix(k.ramp(ao, .30, .95, dark, 1), tuple(v * .08 for v in col), c); h = k.math('MULTIPLY', f, .12); d = .0012
    if brick:
        b = k.n('TexBrick', {'Vector': k.n('CombineXYZ', {0: P[0], 1: P[1]}).outputs[0], 'Color1': (1, 1, 1), 'Color2': (.86, .86, .86), 'Mortar': (0, 0, 0), 'Scale': brick, 'Mortar Size': .022, 'Mortar Smooth': .35, 'Brick Width': .62, 'Row Height': .30}); up = k.ramp(k.up(), .8, .95); h = k.math('MULTIPLY', b.outputs[0], up); d = .010; c = k.mix(k.math('MULTIPLY', k.math('SUBTRACT', 1.0, b.outputs[0]), k.math('MULTIPLY', up, .75)), c, tuple(v * .16 for v in col))
    k.finish(c, k.math('ADD', rough, k.math('MULTIPLY', f, .05)), k.bump(h, d, 1.0, N), m, spec=.6, coat=coat); return ma
def bgmat(name, a, b, rough=.42, bump=.0015, scale=5, cy=.12, rad=1.2, m=.35):
    ma, k = newmat(name); P = k.n('SeparateXYZ', {0: k.n('NewGeometry').outputs['Position']}).outputs; y = k.math('SUBTRACT', P[1], cy); r = k.math('SQRT', k.math('ADD', k.math('MULTIPLY', P[0], P[0]), k.math('MULTIPLY', y, y))); n = k.noise(scale, 6, .6); c = k.mix(k.ramp(r, .05, rad), a, b); c = k.mix(k.ramp(n, .3, .75, 0, .22), c, tuple(v * .5 for v in b)); k.finish(c, rough, k.bump(k.noise(140, 3), bump), m, spec=.4); return ma
def mats():
    gl, k = newmat('gl'); k.finish((.05, .01, .0), .9, spec=0, emit=(1, .34, .012), emitE=1.0)
    G = (1.0, .56, .12)
    return dict(redf=metal('rf', (.62, .006, .010), .45, .4, 0), glow=gl, gold=metal('g', G), cgold=metal('cg', G, .2, brick=13), cpale=metal('cp', (1.0, .80, .46), .2, brick=13), cblack=metal('ck', (.05, .055, .075), .32, brick=17), pale=metal('p', (1.0, .74, .34), .15), bronze=metal('b', (.60, .30, .12), .24), steel=metal('s', (.78, .82, .88), .11), dark=metal('d', (.10, .05, .025), .35, m=.4), red=metal('r', (.50, .008, .012), .2, .4, .35, .5), blue=metal('bl', (.010, .085, .46), .2, .4, .35, .5), green=metal('gr', (.004, .26, .15), .2, .4, .35, .5), purple=metal('pu', (.20, .02, .40), .2, .4, .35, .5), black=metal('bk', (.020, .024, .034), .22, m=.5, coat=.6), wax=metal('w', (.46, .006, .010), .26, .45, 0, .6), teal=metal('t', (.008, .10, .12), .4, .4, .3), ivory=metal('i', (.86, .78, .62), .35, .5, 0), rock=metal('ro', (.20, .25, .38), .55, .5, 0, sweep=0))
def poly(loops, mat, z=0, depth=.05, bev=.014, smooth=False):
    """2B şekil: ilk halka dış, diğerleri delik. Tabanı z, kalınlığı depth"""
    c = bpy.data.curves.new('p', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = max(.001, depth / 2 - bev); c.bevel_depth = bev; c.bevel_resolution = 3; c.offset = -bev
    for L_ in loops:
        s = c.splines.new('POLY'); s.points.add(len(L_) - 1); s.use_cyclic_u = True
        for p, (x, y) in zip(s.points, L_): p.co = (x, y, 0, 1)
    o = bpy.data.objects.new('p', c); o.location.z = z + depth / 2; bpy.context.collection.objects.link(o); c.materials.append(mat); return o
def bg(mat, st=False):
    bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, 0)); bpy.context.object.data.materials.append(mat)
    if st: stars(mat)
circ = lambda x, y, r, n=96, a0=0, a1=2 * pi: [(x + r * cos(a0 + (a1 - a0) * i / n), y + r * sin(a0 + (a1 - a0) * i / n)) for i in range(n if a1 - a0 > 6.28 else n + 1)]
def arch(x, y, w, h, n=16, pt=0): return [(x - w, y), (x + w, y)] + [(x + w * cos(pi * i / n), y + h - w + (w * sin(pi * i / n)) * (1 + pt * sin(pi * i / n))) for i in range(n + 1)]
def top(x0, x1, y, n, h, over=0.0, lip=.05):
    """mazgallı kule başı: soldan sağa"""
    out = []
    if over: out += [(x0, y - lip - over), (x0 - over, y - lip)]
    a, b = x0 - over, x1 + over; w = (b - a) / (2 * n - 1)
    for i in range(n): out += [(a + 2 * i * w, y + (h if 1 else 0)), (a + (2 * i + 1) * w, y + h)] + ([(a + (2 * i + 1) * w, y), (a + (2 * i + 2) * w, y)] if i < n - 1 else [])
    if over: out += [(x1 + over, y - lip), (x1, y - lip - over)]
    return out
def castle2(s=1, x=0, y=0, base=-.55, wide=True):
    """kale dış çizgisi ve delikleri; ortada baş kule, yanlarda burçlar"""
    o = [(-.64, base)] + top(-.60, -.36, .06, 3, .07, .035) + top(-.36, -.20, -.16, 2, .055) + top(-.20, .20, .40, 4, .085, .05) + top(.20, .36, -.16, 2, .055) + top(.36, .60, .06, 3, .07, .035) + [(.64, base)]
    ho = [arch(0, base + .0, .105, .30, pt=.25)]; ho[0] = [(a, max(b, base + .001)) for a, b in ho[0]]
    ho = [arch(0, base + .05, .10, .27, pt=.25), arch(0, .14, .042, .15), arch(-.48, -.16, .030, .12), arch(.48, -.16, .030, .12), arch(-.105, -.08, .028, .10), arch(.105, -.08, .028, .10)]
    f = lambda L_: [(x + a * s, y + b * s) for a, b in L_]; return [f(o)] + [f(h) for h in ho]
def flag(m1, m2, x, y, s, z):
    poly([[(x - .010 * s, y), (x + .010 * s, y), (x + .010 * s, y + .36 * s), (x - .010 * s, y + .36 * s)]], m1, z, .04, .004)
    up = [(x + .012 * s + .32 * s * t, y + .345 * s + sin(t * 5) * .022 * s) for t in np.linspace(0, 1, 14)]; dn = [(a, b - .16 * s * (1 - .25 * t)) for (a, b), t in zip(up, np.linspace(0, 1, 14))]; dn[-1] = (dn[-1][0], dn[-1][1] - .0); poly([up + [(x + .24 * s, y + .275 * s + .02 * s)] + dn[::-1]], m2, z, .035, .006)
def castle_on(M_, s, x, y, z, body='cgold', d=.09, fl='redf', back='dark'):
    c = castle2(s, x, y); poly([[(x + (a - x) * .93, y - .1 * s + (b - y + .1 * s) * .93) for a, b in c[0]]], M_[back], z, d * .3, .002); poly(c, M_[body], z, d, .017 * min(1, s * 1.15))
    if fl: flag(M_['gold'] if body[0] == 'c' else M_[body], M_[fl], x, y + s * .47, s, z + d * .2)
def stars(mat, q=.40, w=.013, d=.012):
    """zeminde hafif kabartma: sekiz köşeli Selçuklu yıldızı örgüsü"""
    sq = lambda x, y, r, a: [(x + r * cos(a + i * pi / 2), y + r * sin(a + i * pi / 2)) for i in range(4)]
    for i in range(-3, 4):
        for j in range(-3, 4):
            for a in (0, pi / 4): poly([sq(i * q, j * q, q * .5, a), sq(i * q, j * q, q * .5 - w * 1.4, a)], mat, 0, d, .003)
            for a in (0, pi / 4): poly([sq((i + .5) * q, (j + .5) * q, q * .207, a), sq((i + .5) * q, (j + .5) * q, q * .207 - w * 1.2, a)], mat, 0, d, .003)
def shield(k=1.0, x=0, y=0):
    r = [(0, .80), (.30, .72), (.62, .70), (.66, .30), (.60, -.10), (.46, -.44), (.25, -.68), (0, -.86)];
    def cr(P, n=8):
        o = []
        for i in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            for t in np.linspace(0, 1, n, endpoint=False): o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
        return o + [P[-1]]
    R = cr(r[:3]) + cr(r[2:])[1:]; return [(x + a * k, y + b * k) for a, b in R + [(-a, b) for a, b in R[-2:0:-1]]]
def rot(P, a, x=0, y=0): return [(x + px * cos(a) - py * sin(a), y + px * sin(a) + py * cos(a)) for px, py in P]
def sword(M_, a, s, z, x=0, y=0):
    r = lambda P: rot([(p * s, q * s) for p, q in P], a, x, y)
    poly([r([(-.055, -.42), (.055, -.42), (.05, .80), (0, .96), (-.05, .80)])], M_['steel'], z, .05, .022); poly([r([(-.010, -.40), (.010, -.40), (.008, .62), (-.008, .62)])], M_['steel'], z + .035, .025, .004)
    poly([r([(-.24, -.50), (-.27, -.42), (-.20, -.41), (0, -.38), (.20, -.41), (.27, -.42), (.24, -.50), (0, -.47)])], M_['gold'], z, .085, .016); poly([r([(-.038, -.78), (.038, -.78), (.034, -.46), (-.034, -.46)])], M_['dark'], z, .07, .016); poly([r(circ(0, -.83, .075, 32))], M_['gold'], z, .09, .02)
def ring(m, r0, r1, z, d, b=.012, n=160): poly([circ(0, 0, r1, n), circ(0, 0, r0, n)], m, z, d, b)
def beads(m, r, n, s, z):
    for i in range(n): a = 2 * pi * i / n; bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=s, location=(r * cos(a), r * sin(a), z)); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth()
def letterA(k=1, x=0, y=0):  # tepesi burçlu anıtsal A
    f = lambda P: [(x + a * k, y + b * k) for a, b in P]
    o = [(-.74, -.66), (-.74, -.58), (-.63, -.55)] + top(-.155, .155, .56, 3, .09, .045, .05) + [(.63, -.55), (.74, -.58), (.74, -.66), (.26, -.66), (.26, -.58), (.36, -.55), (.27, -.27), (-.27, -.27), (-.36, -.55), (-.26, -.58), (-.26, -.66)]
    return [f(o), f([(-.215, -.10), (.215, -.10), (.075, .30)] + arch(0, .30, .075, .10)[2:][::1] + [(-.075, .30)])]
def eagle(M_, m, z, s=1.0, y=0, x=0):
    f = lambda P: [(x + a * s, y + b * s) for a, b in P]
    def fe(L_, w): return [(0, -w * .35), (L_ * .35, -w * .55), (L_ * .8, -w * .5), (L_, 0), (L_ * .8, w * .42), (L_ * .35, w * .5), (0, w * .35)]
    for sg in (-1, 1):
        for i in range(8):  # uçuş tüyleri
            t = i / 7; ang = math.radians(74 - t * 128); L_ = .60 - .22 * t - .10 * (1 - t) ** 3; ox, oy = .30 - .16 * t, .24 - .22 * t; P = rot(fe(L_, .125), ang, ox, oy); poly([f([(sg * a, b) for a, b in P])], M_[m], z + .012 * i, .055, .014)
        for i in range(6):
            t = i / 5; ang = math.radians(58 - t * 110); P = rot(fe(.27 - .06 * t, .10), ang, .24 - .12 * t, .20 - .18 * t); poly([f([(sg * a, b) for a, b in P])], M_[m], z + .09 + .008 * i, .05, .014)
        poly([f([(sg * a, b) for a, b in [(.04, .16), (.14, .27), (.27, .33), (.34, .28), (.28, .16), (.17, .02), (.05, -.06)]])], M_[m], z + .13, .06, .022)
        poly([f([(sg * a, b) for a, b in [(.05, -.24), (.13, -.27), (.16, -.40), (.21, -.47), (.13, -.44), (.10, -.50), (.075, -.43), (.03, -.46), (.06, -.36)]])], M_['gold'], z + .1, .05, .012)
    for i, a in enumerate((-32, 32, -17, 17, 0)): poly([f(rot(fe(.40, .12), math.radians(-90 + a), 0, -.24))], M_[m], z + .02 * (i // 2 + 1), .05, .014)
    poly([f([(0, .30), (.10, .22), (.135, .04), (.11, -.16), (0, -.34), (-.11, -.16), (-.135, .04), (-.10, .22)])], M_[m], z + .15, .10, .045)
    poly([f([(-.075, .20), (-.085, .33), (-.06, .42), (.02, .455), (.09, .425), (.125, .37), (.20, .345), (.205, .30), (.185, .262), (.175, .30), (.115, .30), (.085, .24), (.09, .18)])], M_[m], z + .19, .08, .026); poly([f([(.115, .30), (.12, .372), (.20, .348), (.207, .30), (.186, .258), (.174, .30)])], M_['gold'], z + .21, .075, .012); poly([f(circ(.055, .375, .016, 20))], M_['black'], z + .255, .03, .005)
def mountain(M_, m, P, z, d): poly([P], M_[m], z, d, .012)
def ridge(P, m, z, h=.10):
    """yüzleri kırılan dağ: her tepeden tabana iki yamaç"""
    V = []; F = []
    for (x0, y0), (xp, yp), (x1, y1), xm in P:
        k = len(V); V += [(x0, y0, z), (xp, yp, z + h * .5), (x1, y1, z), (xm, min(y0, y1), z + h), ((xp + xm) / 2 - .05, (yp + y0) / 2 + .05, z + h * .95), ((xp + xm) / 2 + .07, (yp + y1) / 2, z + h * .6)]; F += [(k, k + 4, k + 1), (k, k + 3, k + 4), (k + 1, k + 4, k + 5), (k + 4, k + 3, k + 5), (k + 1, k + 5, k + 2), (k + 5, k + 3, k + 2)]
    me = bpy.data.meshes.new('d'); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new('d', me); bpy.context.collection.objects.link(o); me.materials.append(m)
def text(s, size, x, y, z, mat):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.extrude = .02; c.bevel_depth = .005; c.materials.append(mat); o = bpy.data.objects.new('t', c); o.location = (x, y, z); bpy.context.collection.objects.link(o)

def l1(M_): bg(bgmat('z', (.012, .26, .27), (.002, .022, .030)), 1); castle_on(M_, .98, 0, -.07, 0, d=.15)
def l2(M_, zemin=True):
    if zemin: bg(bgmat('z', (.075, .095, .15), (.006, .008, .014)), 1)
    poly([shield(1.0)], M_['gold'], 0, .13, .04); poly([shield(.87, 0, -.004)], M_['red'], .08, .07, .02); castle_on(M_, .62, 0, .07, .14, d=.06, fl=None)
def l3(M_): bg(bgmat('z', (.50, .016, .018), (.040, .001, .004)), 1); poly(letterA(1.0, 0, .01), M_['gold'], 0, .19, .034)
def l4(M_):
    bg(bgmat('z', (.035, .12, .38), (.003, .006, .030), cy=.24)); mo, k = newmat('mo'); k.finish(k.mix(k.ramp(k.noise(3.5, 5, .6), .4, .65), (1, .70, .30), (.80, .46, .14)), .6, emit=(1, .58, .18), emitE=.12); poly([circ(0, .22, .60)], mo, 0, .03, .008); castle_on(M_, .56, 0, .27, .12, body='cblack', d=.06, fl='redf', back='glow')
    rng = np.random.default_rng(3)
    def crag(top_y, hw, spread, m, z0, zh, nx, ny, cx=0):
        V = []; F = []
        for j in range(ny + 1):
            t = j / ny; y = top_y - (top_y + 1.15) * t; w = hw + spread * t ** .85
            for i in range(nx + 1): u = i / nx * 2 - 1; e = 0 < i < nx; V.append((cx + u * w + (rng.uniform(-.4, .4) * w / nx if e else rng.uniform(-.03, .03)), y + (rng.uniform(-.045, .045) if j else 0), z0 + zh * (1 - abs(u) ** 1.4) + (rng.uniform(-.09, .09) if e and j else 0)))
        for j in range(ny):
            for i in range(nx): a = j * (nx + 1) + i; F += [(a, a + nx + 1, a + 1), (a + 1, a + nx + 1, a + nx + 2)] if (i + j) % 2 else [(a, a + nx + 1, a + nx + 2), (a, a + nx + 2, a + 1)]
        me = bpy.data.meshes.new('d'); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new('d', me); bpy.context.collection.objects.link(o); me.materials.append(m)
    crag(-.34, .02, .75, M_['teal'], .02, .10, 6, 5, -.78); crag(-.28, .02, .75, M_['teal'], .02, .10, 6, 5, .80); crag(-.012, .39, .42, M_['rock'], .19, .24, 9, 7)
def l5(M_):
    bg(bgmat('z', (.010, .24, .15), (.002, .022, .018)), 1)
    for s in (-1, 1): sword(M_, s * .80, 1.04, .02 + (.06 if s > 0 else 0), 0, .02)
    poly([shield(.80, 0, -.01)], M_['gold'], .16, .11, .032); poly([shield(.69, 0, -.012)], M_['blue'], .23, .06, .016); castle_on(M_, .50, 0, .04, .28, d=.055, fl=None)
def l6(M_):
    bg(bgmat('z', (.62, .47, .28), (.20, .12, .05), .8, .004, 7, m=0)); rng = np.random.default_rng(4); P = []
    for i in range(180): a = 2 * pi * i / 180; r = .80 + .035 * sin(a * 3 + 1) + .028 * sin(a * 5 + 2) + .018 * sin(a * 9); P.append((r * cos(a), r * sin(a)))
    poly([P], M_['wax'], 0, .12, .055); ring(M_['wax'], .60, .66, .10, .05, .022); beads(M_['wax'], .705, 48, .014, .12); castle_on(M_, .70, 0, .01, .10, body='wax', d=.06, fl='wax', back='wax')
def l7(M_):
    bg(bgmat('z', (.10, .02, .03), (.010, .003, .005)), 1); poly([circ(0, 0, .90, 180)], M_['bronze'], 0, .08, .03); ring(M_['gold'], .82, .90, .05, .07, .022, 180); beads(M_['gold'], .765, 72, .017, .09); ring(M_['gold'], .55, .565, .07, .03, .006); castle_on(M_, .66, 0, .02, .07, body='cpale', d=.06, fl=None, back='dark')
    try: bpy.data.fonts.load
    except Exception: pass
    for i in range(-2, 3):
        a = -pi / 2 + i * .24; cx, cy = .665 * cos(a), .665 * sin(a); r_ = .058 if i == 0 else .040
        poly([[(cx + (r_ if j % 2 == 0 else r_ * .62) * cos(a + j * pi / 8), cy + (r_ if j % 2 == 0 else r_ * .62) * sin(a + j * pi / 8)) for j in range(16)]], M_['pale'], .08, .035, .006)
    s = 'ALAMUT KALESİ'
    for i, ch_ in enumerate(s):
        a = pi / 2 + (len(s) - 1) / 2 * .215 - i * .215; c = bpy.data.curves.new('t', 'FONT'); c.body = ch_; c.size = .17; c.align_x = 'CENTER'; c.extrude = .016; c.bevel_depth = .005; c.materials.append(M_['pale']); c.font = bpy.data.fonts.load('C:/Windows/Fonts/georgiab.ttf', check_existing=True); o = bpy.data.objects.new('t', c); o.location = (.60 * cos(a), .60 * sin(a), .09); o.rotation_euler[2] = a - pi / 2; bpy.context.collection.objects.link(o)
def l8(M_):  # burçlardan taç
    bg(bgmat('z', (.20, .03, .42), (.014, .002, .040)), 1); X = [-.62, -.31, 0, .31, .62]; H = [.20, .06, .46, .06, .20]; o = [(-.60, -.46)];
    L_ = [(-.70, -.46)]
    for x, h, w in zip(X, H, (.13, .10, .16, .10, .13)): L_ += [(x - w, -.14)] * (x > -.6) + top(x - w, x + w, h, 3, .075, .035) + [(x + w, -.14)] * (x < .6)
    L_ += [(.70, -.46)]; holes = [arch(x, h - .33 if abs(x) != .31 else -.10, .035, .17 if abs(x) != .31 else .1) for x, h in zip(X, H)]; poly([[(a * .95, (b + .1) * .95 - .1) for a, b in L_]], M_['dark'], 0, .03, .002); poly([L_] + holes, M_['cgold'], 0, .13, .022)
    poly([[(-.76, -.62), (.76, -.62), (.74, -.40), (-.74, -.40)]], M_['pale'], .04, .15, .03)
    for x, m in ((-.5, 'blue'), (-.25, 'green'), (0, 'red'), (.25, 'green'), (.5, 'blue')): poly([[(x + a, -.51 + b) for a, b in ((-.075, 0), (0, .07), (.075, 0), (0, -.07))]], M_[m], .16, .07, .022)
def l9(M_): bg(bgmat('z', (.055, .075, .13), (.005, .007, .014)), 1); eagle(M_, 'gold', 0, 1.14, .10); poly([shield(.30, 0, .10)], M_['gold'], .24, .09, .015); poly([shield(.25, 0, .10)], M_['red'], .30, .045, .008); castle_on(M_, .215, 0, .11, .335, body='pale', d=.045, fl=None)
def l10(M_): pass
def tile():  # oyunun kendisi: dört renkli zemin üstünde kale
    sc = reset('bahar'); sc.render.film_transparent = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = .75; M_ = mats(); s = bpy.data.objects['sun']; s.data.energy = 4.8; s.rotation_euler = (Vector((-.9, -.35, .85))).to_track_quat('Z', 'Y').to_euler()
    q = 1.05
    for i, (sx, sy, m) in enumerate(((-1, -1, 'red'), (1, -1, 'blue'), (1, 1, 'green'), (-1, 1, 'purple'))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * q / 2, sy * q / 2, -.14)); o = bpy.context.object; o.scale = (q - .02, q - .02, .28); bpy.ops.object.transform_apply(scale=True); b = o.modifiers.new('b', 'BEVEL'); b.width = .05; b.segments = 4; o.data.materials.append(M_[m])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -.23)); o = bpy.context.object; o.scale = (2 * q + .20, 2 * q + .20, .30); bpy.ops.object.transform_apply(scale=True); b = o.modifiers.new('b', 'BEVEL'); b.width = .07; b.segments = 4; o.data.materials.append(M_['gold'])
    h = heights('al', lambda: peak_h(11, N=360, plateau=.56, H=.86)); terrain(h, 1.02, 'crag'); g = Geo(1, bevel=.0025); mx, mf, mz = alamut(g, .79, 1.12); g.cyl('gold', mx, mf, .014, mz, mz + .42); g.raw('red', [(mx, mf, mz + .40), (mx + .20, mf, mz + .37), (mx + .40, mf, mz + .33), (mx + .20, mf, mz + .24), (mx, mf, mz + .19)], [(0, 1, 3, 4), (1, 2, 3)]); g.build(); rng = np.random.default_rng(5)
    for i in range(22): a = rng.uniform(0, 6.28); r = rng.uniform(.78, .98); pine(cos(a) * r, sin(a) * r, rng.uniform(.18, .28), i, zat(h, 1.02, cos(a) * r, sin(a) * r) - .015)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -.38)); ma = bgmat('z', (.05, .16, .24), (.003, .010, .022), .6, rad=3.6, cy=.6, m=0); bpy.context.object.data.materials.append(ma)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 3.75; o = bpy.data.objects.new('c', c); d = Vector((-.62, -.80, .72)).normalized(); o.location = d * 14 + Vector((0, 0, .42)); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o; sc.render.resolution_x = sc.render.resolution_y = 1024
for w in sys.argv[sys.argv.index('--') + 1:]:
    if w == '10': tile()
    else: setup(); globals()['l' + w](mats())
    render(os.path.join(OUT, w + '.png')); print('LOGO', w, flush=True)
# seçilen logo (2): 'tam' ikon zemini, 'mask' telefonun kırpma payıyla, 'arma' saydam
    if w == '2':
        cam = bpy.context.scene.camera.data; cam.ortho_scale = 2.42; render(os.path.join(OUT, 'mask.png')); cam.ortho_scale = 2.02; render(os.path.join(OUT, 'tam.png'))
        setup(); l2(mats(), False); bpy.context.scene.render.film_transparent = True; bpy.context.scene.camera.data.ortho_scale = 1.76; render(os.path.join(OUT, 'arma.png'))
