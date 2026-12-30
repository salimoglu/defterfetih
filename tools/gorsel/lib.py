import bpy, math, random, os, sys
import numpy as np
from mathutils import noise as mn, Vector

PITCH = math.radians(40)          # tepeden bakıştan sapma: zemin cos40, yükseklik sin40 ile kısalır
KY, KZ = math.cos(PITCH), math.sin(PITCH)
PPU = 160                         # kare başına piksel

THEMES = {
  'bahar': dict(sun=(1.0, .93, .80), sunE=4.4, elev=48, sky=(.52, .68, .95), skyE=.95, g=[(.105, .155, .032), (.19, .225, .055), (.068, .105, .024)], dirt=(.26, .19, .11), rock=[(.30, .26, .21), (.10, .088, .075)], snow=.0, snowline=.72, water=(.010, .050, .058), leaf=[(.05, .11, .018), (.10, .17, .03)], night=0),
  'col':   dict(sun=(1.0, .83, .60), sunE=4.6, elev=44, sky=(.70, .66, .72), skyE=.85, g=[(.52, .34, .16), (.64, .44, .22), (.42, .26, .12)], dirt=(.40, .22, .11), rock=[(.50, .24, .12), (.25, .10, .055)], snow=.0, snowline=9, water=(.008, .085, .085), leaf=[(.07, .11, .025), (.13, .16, .04)], night=0),
  'kis':   dict(sun=(1.0, .90, .78), sunE=3.1, elev=40, sky=(.60, .74, 1.0), skyE=1.0, g=[(.78, .82, .87), (.87, .90, .93), (.67, .73, .81)], dirt=(.30, .27, .25), rock=[(.24, .24, .26), (.10, .105, .12)], snow=1.0, snowline=.12, water=(.05, .16, .22), leaf=[(.02, .05, .03), (.04, .075, .04)], night=0),
  'gece':  dict(sun=(.55, .70, 1.0), sunE=1.7, elev=48, sky=(.16, .24, .52), skyE=.62, g=[(.085, .13, .045), (.14, .175, .065), (.055, .09, .032)], dirt=(.2, .16, .11), rock=[(.29, .27, .25), (.10, .095, .095)], snow=.0, snowline=.72, water=(.012, .05, .09), leaf=[(.04, .085, .025), (.075, .125, .035)], night=1),
}

# ---------------------------------------------------------------- malzemeler
class Nodes:
    def __init__(s, mat):
        mat.use_nodes = True; s.t = mat.node_tree; s.t.nodes.clear()
        s.out = s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s, kind, ins=None, **props):
        x = s.t.nodes.new('ShaderNode' + kind)
        for k, v in props.items(): setattr(x, k, v)
        for k, v in (ins or {}).items(): s.put(x.inputs[k], v)
        return x
    def put(s, sock, v):
        if hasattr(v, 'is_output'): s.t.links.new(v, sock)
        elif hasattr(v, 'outputs'): s.t.links.new(v.outputs[0], sock)
        else:
            if isinstance(v, tuple) and len(v) == 3 and sock.type == 'RGBA': v = (*v, 1)
            sock.default_value = v
    def math(s, op, a, b=0.0, c=None):
        x = s.t.nodes.new('ShaderNodeMath'); x.operation = op; s.put(x.inputs[0], a); s.put(x.inputs[1], b)
        if c is not None: s.put(x.inputs[2], c)
        return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode
        s.put(x.inputs[0], f); s.put(x.inputs[6], a); s.put(x.inputs[7], b); return x.outputs[2]
    def ramp(s, f, lo, hi, a=0.0, b=1.0):
        x = s.t.nodes.new('ShaderNodeMapRange'); x.interpolation_type = 'SMOOTHSTEP'
        for i, v in enumerate((f, lo, hi, a, b)): s.put(x.inputs[i], v)
        return x.outputs[0]
    def noise(s, scale, detail=6, rough=.6, vec=None, dist=0.0):
        ins = {'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}
        if vec is not None: ins['Vector'] = vec
        else: ins['Vector'] = s.pos()
        return s.n('TexNoise', ins).outputs[0]
    def pos(s):
        if not hasattr(s, '_p'): s._p = s.n('TexCoord').outputs['Object']
        return s._p
    def xyz(s):
        if not hasattr(s, '_x'): s._x = s.n('SeparateXYZ', {0: s.pos()})
        return s._x.outputs
    def up(s):
        if not hasattr(s, '_u'): s._u = s.n('SeparateXYZ', {0: s.n('NewGeometry').outputs['Normal']})
        return s._u.outputs[2]
    def bump(s, h, dist, strength=1.0, normal=None):
        ins = {'Height': h, 'Distance': dist, 'Strength': strength}
        if normal is not None: ins['Normal'] = normal
        return s.n('Bump', ins).outputs[0]
    def finish(s, color, rough=.8, normal=None, metal=0.0, snow=0.0, emit=None, emitE=0.0, alpha=None, spec=.35, sheen=0.0, coat=0.0):
        if snow:
            f = s.math('MULTIPLY', s.ramp(s.math('ADD', s.up(), s.math('MULTIPLY', s.math('SUBTRACT', s.noise(22, 4), .5), .5)), .55, .82), snow)
            color = s.mix(f, color, (.86, .90, .95)); rough = s.math('MAXIMUM', rough, s.math('MULTIPLY', f, .7)); metal = 0.0 if not metal else s.math('MULTIPLY', s.math('SUBTRACT', 1.0, f), metal)
        ins = {'Base Color': color, 'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec, 'Sheen Weight': sheen, 'Coat Weight': coat}
        if normal is not None: ins['Normal'] = normal
        if emit: ins['Emission Color'] = emit; ins['Emission Strength'] = emitE
        b = s.n('BsdfPrincipled', ins); r = b.outputs[0]
        if alpha is not None: r = s.n('MixShader', {0: alpha, 1: s.n('BsdfTransparent'), 2: b}).outputs[0]
        s.t.links.new(r, s.out.inputs[0]); return b

MATS = {}
def yard(name, paved):
    m, k = newmat(name); x = k.xyz(); r = k.math('SQRT', k.math('ADD', k.math('MULTIPLY', x[0], x[0]), k.math('MULTIPLY', x[1], x[1]))); n = k.noise(5, 7, .65); f = k.noise(50, 4, .7)
    base = (.62, .66, .72) if T['snow'] else (.42, .29, .16) if T is THEMES['col'] else (.29, .235, .16)
    c = k.mix(k.ramp(n, .3, .7), tuple(v * .75 for v in base), tuple(min(1, v * 1.2) for v in base)); h = f
    if paved:
        br = k.n('TexBrick', {'Vector': k.pos(), 'Color1': (1, 1, 1), 'Color2': (.62, .62, .62), 'Mortar': (.3, .3, .3), 'Scale': 9, 'Mortar Size': .018, 'Brick Width': .6, 'Row Height': .4})
        on = k.ramp(k.math('ADD', r, k.math('MULTIPLY', k.math('SUBTRACT', n, .5), .5)), .80, .98, 1, 0); pv = (.46, .42, .36) if not T['snow'] else (.50, .51, .53); c = k.mix(on, c, k.mix(1.0, pv, br.outputs[0], 'MULTIPLY')); h = k.math('ADD', f, k.math('MULTIPLY', br.outputs[1], -.8))
    c = k.mix(k.ramp(f, .5, .8, 0, .3), c, tuple(v * .5 for v in base))
    al = k.ramp(k.math('ADD', r, k.math('MULTIPLY', k.math('SUBTRACT', n, .5), .55)), .88, 1.12, 1, 0); k.finish(c, .9, k.bump(h, .006), alpha=al, spec=.2); return m
T = THEMES['bahar']
def newmat(name):
    m = bpy.data.materials.new(name); return m, Nodes(m)

def wallcoord(k, sx, sz):
    x = k.xyz(); u = k.math('ADD', x[0], x[1])
    return k.n('CombineXYZ', {0: k.math('MULTIPLY', u, sx), 1: k.math('MULTIPLY', x[2], sz)}).outputs[0]

def masonry(name, col, var=.35, scale=22, weather=.45, rough=.86, depth=.006):
    m, k = newmat(name); sn = T['snow']
    br = k.n('TexBrick', {'Vector': wallcoord(k, 1, 1), 'Color1': (1, 1, 1), 'Color2': tuple([1 - var] * 3), 'Mortar': (.5, .5, .5), 'Scale': scale, 'Mortar Size': .022, 'Mortar Smooth': .3, 'Brick Width': .62, 'Row Height': .3})
    up = k.ramp(k.up(), .6, .8)
    bc = k.mix(up, br.outputs[0], (.88, .88, .88))
    c = k.mix(1.0, col, bc, 'MULTIPLY')
    big = k.noise(5, 5); c = k.mix(k.ramp(big, .38, .7, 0, weather), c, tuple(x * .55 for x in col))
    streak = k.noise(1, 5, vec=wallcoord(k, 26, 3)); c = k.mix(k.ramp(streak, .5, .78, 0, weather * .8), c, tuple(x * .45 for x in col))
    fine = k.noise(90, 3); c = k.mix(k.ramp(fine, .3, .7, 0, .22), c, tuple(min(1, x * 1.35) for x in col))
    h = k.math('ADD', k.math('MULTIPLY', br.outputs[1], -1.0), k.math('MULTIPLY', fine, .55))
    k.finish(c, rough, k.bump(h, depth), snow=sn); return m

def plain(name, col, rough=.6, metal=0.0, var=.25, scale=14, bump=.002, snow=1, sheen=0.0, coat=0.0):
    m, k = newmat(name); n = k.noise(scale, 6)
    c = k.mix(k.ramp(n, .3, .72), tuple(x * (1 - var) for x in col), tuple(min(1, x * (1 + var)) for x in col))
    k.finish(c, rough, k.bump(k.noise(scale * 5, 4), bump), metal, T['snow'] * snow, sheen=sheen, coat=coat); return m

def rooftile(name, col, rows=30, var=.4):
    m, k = newmat(name); x = k.xyz()
    # sıralar yükseklik boyunca, oluklar yatay eksen boyunca
    a = k.math('ABSOLUTE', k.math('SINE', k.math('MULTIPLY', k.math('ADD', x[0], x[1]), rows * 3.1416)))
    r = k.math('FRACT', k.math('MULTIPLY', x[2], rows * .9))
    n = k.noise(9, 5); cell = k.noise(60, 2)
    c = k.mix(k.ramp(n, .3, .7), tuple(v * (1 - var) for v in col), tuple(min(1, v * 1.25) for v in col))
    c = k.mix(k.ramp(cell, .35, .65, 0, .5), c, tuple(v * .6 for v in col))
    c = k.mix(k.ramp(a, .0, .45, .55, 0), c, tuple(v * .3 for v in col))
    k.finish(c, .75, k.bump(k.math('ADD', a, k.math('MULTIPLY', r, .5)), .008), snow=T['snow']); return m

def leadroof(name, col, ribs=0, rough=.42):
    m, k = newmat(name); x = k.xyz()
    n = k.noise(8, 6); st = k.noise(1, 4, vec=wallcoord(k, 30, 4))
    c = k.mix(k.ramp(n, .3, .7), tuple(v * .72 for v in col), tuple(min(1, v * 1.25) for v in col)); c = k.mix(k.ramp(st, .5, .8, 0, .5), c, tuple(min(1, v * 1.5) for v in col))
    seam = k.math('FRACT', k.math('MULTIPLY', x[2], 22)); k.finish(c, rough, k.bump(k.ramp(seam, 0, .12), .003), .35, T['snow'], spec=.5); return m

def mosaic(name, a, b, c3, scale=38):
    m, k = newmat(name); v = wallcoord(k, scale, scale)
    ch = k.n('TexChecker', {'Vector': v, 'Color1': a, 'Color2': b, 'Scale': 1.0}); vo = k.n('TexVoronoi', {'Vector': v, 'Scale': 1.0}, feature='F1', distance='MANHATTAN')
    c = k.mix(k.ramp(vo.outputs[0], .30, .34, 1, 0), ch.outputs[0], c3); x = k.xyz()
    band = k.math('FRACT', k.math('MULTIPLY', x[2], 6.5)); c = k.mix(k.ramp(band, .86, .88, 0, 1), c, (.82, .74, .5))
    c = k.mix(k.ramp(k.noise(7, 4), .35, .75, 0, .5), c, tuple(q * .45 for q in a)); c = k.mix(k.ramp(k.up(), .6, .8), c, (.40, .34, .25))
    k.finish(c, .38, k.bump(vo.outputs[0], .002), snow=T['snow'], coat=.12, spec=.4); return m

def rockmat(name, fade=True, snowline=None, foot=.05, grass=1.0):
    m, k = newmat(name); x = k.xyz(); up = k.up(); A, B = T['rock']
    sl = T['snowline'] if snowline is None else snowline
    n1 = k.noise(4, 10, .65); n2 = k.noise(17, 10, .7, dist=.6); n3 = k.noise(70, 6, .7)
    strat = k.noise(1, 6, .6, vec=k.n('CombineXYZ', {0: k.math('MULTIPLY', x[0], 1.2), 1: k.math('MULTIPLY', x[1], 1.2), 2: k.math('MULTIPLY', x[2], 26)}).outputs[0], dist=.4)
    c = k.mix(k.ramp(n1, .35, .66), B, A); c = k.mix(k.ramp(strat, .42, .62, 0, .65), c, tuple(v * .5 for v in A)); c = k.mix(k.ramp(n3, .5, .75, 0, .5), c, tuple(min(1, v * 1.5) for v in A))
    # etekte toprak ve ot
    h = k.math('ADD', x[2], k.math('MULTIPLY', k.math('SUBTRACT', n2, .5), .28))
    grass = k.math('MULTIPLY', k.ramp(h, .10, .42, grass, 0), k.ramp(k.math('ADD', up, k.math('MULTIPLY', k.math('SUBTRACT', n3, .5), .5)), .48, .74)); c = k.mix(grass, c, k.mix(k.ramp(n3, .35, .65), T['g'][2], T['g'][1]))
    if sl < 5:
        s = k.math('MULTIPLY', k.ramp(k.math('ADD', x[2], k.math('MULTIPLY', k.math('SUBTRACT', n1, .5), .5)), sl - .10, sl + .12), k.ramp(k.math('ADD', up, k.math('MULTIPLY', k.math('SUBTRACT', n2, .5), .55)), .42, .62))
        c = k.mix(s, c, (.88, .92, .97)); rough = k.ramp(s, 0, 1, .92, .55)
    else: rough = .92
    hh = k.math('ADD', k.math('ADD', n2, k.math('MULTIPLY', strat, .5)), k.math('MULTIPLY', n3, .4))
    alpha = k.ramp(k.math('ADD', x[2], k.math('MULTIPLY', k.math('SUBTRACT', n2, .5), .12)), .004, foot) if fade else None
    k.finish(c, rough, k.bump(hh, .035), alpha=alpha, spec=.25); return m

def groundmat(name, alpha_r=None, shape=None):
    m, k = newmat(name); a, b, d = T['g']; kis = T['snow'] > 0
    n1 = k.noise(.42, 6, .55); n2 = k.noise(2.2, 8, .65); n3 = k.noise(13, 8, .7); n4 = k.noise(65, 5, .75)
    c = k.mix(k.ramp(n1, .38, .62), a, b); c = k.mix(k.ramp(n2, .52, .72, 0, .75), c, d); c = k.mix(k.ramp(n3, .5, .74, 0, .5), c, tuple(min(1, v * 1.35) for v in b)); c = k.mix(k.ramp(n4, .5, .8, 0, .55), c, tuple(v * .55 for v in d))
    bare = k.math('MULTIPLY', k.ramp(n2, .60, .70), k.ramp(n3, .4, .6)); c = k.mix(k.math('MULTIPLY', bare, .12 if kis else .55), c, T['dirt'])
    hh = k.math('ADD', k.math('ADD', k.math('MULTIPLY', n2, 1.6), k.math('MULTIPLY', n3, .5)), k.math('MULTIPLY', n4, .22))
    k.finish(c, .62 if kis else .95, k.bump(hh, .07 if not kis else .09), spec=.2); return m

def leafmat(name, cols):
    m, k = newmat(name); r = k.n('NewGeometry').outputs['Random Per Island']; n = k.noise(9, 3)
    c = k.mix(k.math('MULTIPLY', k.math('ADD', r, n), .5), cols[0], cols[1])
    if T['snow']: c = k.mix(k.math('MULTIPLY', k.ramp(k.up(), .25, .7), k.ramp(n, .3, .55)), c, (.85, .9, .95))
    d = k.n('BsdfPrincipled', {'Base Color': c, 'Roughness': .6, 'Specular IOR Level': .25}); t = k.n('BsdfTranslucent', {'Color': c})
    k.t.links.new(k.n('MixShader', {0: .28, 1: d, 2: t}).outputs[0], k.out.inputs[0]); return m

def glassmat(name):
    m, k = newmat(name)
    if T['night']: k.finish((.02, .02, .02), .3, emit=(1.0, .50, .16), emitE=5.5)
    else: k.finish((.018, .02, .026), .16, spec=.6)
    return m

def M(name):
    if name in MATS: return MATS[name]
    f = {
      'stone': lambda: masonry('stone', (.44, .36, .265)), 'grey': lambda: masonry('grey', (.36, .335, .30), .4, 20, .5), 'sand': lambda: masonry('sand', (.52, .35, .19)), 'lime': lambda: masonry('lime', (.45, .42, .365), .25, 26, .5),
      'marble': lambda: plain('marble', (.64, .60, .53), .42, var=.12, scale=9), 'cream': lambda: plain('cream', (.55, .46, .34), .8, var=.16), 'lead': lambda: leadroof('lead', (.20, .225, .235)), 'slate': lambda: rooftile('slate', (.085, .095, .115), 44, .3),
      'tile': lambda: rooftile('tile', (.36, .115, .052), 34), 'gold': lambda: plain('gold', (.95, .60, .16), .24, 1.0, .1, snow=0), 'copper': lambda: leadroof('copper', (.13, .33, .25)), 'turq': lambda: leadroof('turq', (.018, .24, .26), rough=.3),
      'mos': lambda: mosaic('mos', (.008, .045, .20), (.015, .16, .22), (.62, .56, .42)), 'mos2': lambda: mosaic('mos2', (.015, .20, .23), (.008, .07, .25), (.7, .66, .52), 44), 'felt': lambda: plain('felt', (.80, .74, .62), .95, var=.12, scale=11, bump=.006, sheen=.4), 'red': lambda: plain('red', (.30, .012, .012), .8, var=.25, sheen=.5, bump=.003),
      'coin': lambda: plain('coin', (.80, .42, .07), .34, .55, .1, snow=0), 'steel': lambda: plain('steel', (.62, .64, .68), .28, 1.0, .1, snow=0), 'wine': lambda: plain('wine', (.20, .008, .012), .85, var=.2, sheen=.5), 'wood': lambda: plain('wood', (.17, .085, .036), .75, var=.4, scale=20, bump=.004), 'dark': lambda: plain('dark', (.02, .016, .014), .9, snow=0), 'glass': lambda: glassmat('glass'),
      'cloth': lambda: plain('cloth', (.80, .72, .56), .9, var=.1, sheen=.3), 'hedge': lambda: plain('hedge', (.035, .085, .015), .9, var=.6, scale=60, bump=.02), 'pave': lambda: masonry('pave', (.27, .225, .165), .45, 11, .6, depth=.004), 'gravel': lambda: plain('gravel', (.36, .29, .20), .95, var=.2, scale=60, bump=.004),
      'yard': lambda: yard('yard', True), 'yard2': lambda: yard('yard2', False),
      'rock': lambda: rockmat('rock'), 'ground': lambda: groundmat('ground'), 'leaf': lambda: leafmat('leaf', T['leaf']), 'pine': lambda: leafmat('pine', [(.012, .04, .014), (.035, .08, .022)]), 'palm': lambda: leafmat('palm', [(.05, .10, .02), (.12, .17, .04)]), 'bark': lambda: plain('bark', (.12, .075, .045), .95, var=.4, scale=40, bump=.006),
    }[name]
    MATS[name] = f(); return MATS[name]

# ---------------------------------------------------------------- geometri: x sağ, f öne, z yukarı
class Geo:
    def __init__(s, scale=1.0, rot=0.0, bevel=.0035):
        s.p = {}; s.s = scale; s.rot = rot; s.bevel = bevel; s.dx = s.df = 0.0; s.dz = 0.0
    def raw(s, mat, vs, fs, smooth=False):
        v, f, sm = s.p.setdefault((mat, smooth), ([], [], smooth)); o = len(v)
        v.extend([((x + s.dx) * s.s, -(q + s.df) * s.s, (z + s.dz) * s.s) for x, q, z in vs]); f.extend([tuple(i + o for i in a) for a in fs])
    def box(s, m, x, f, p, q, z0, z1, tp=1.0):
        a, b = p * tp, q * tp
        s.raw(m, [(x - p, f - q, z0), (x + p, f - q, z0), (x + p, f + q, z0), (x - p, f + q, z0), (x - a, f - b, z1), (x + a, f - b, z1), (x + a, f + b, z1), (x - a, f + b, z1)],
              [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    def lathe(s, m, x, f, prof, n=40, smooth=True, ribs=0, depth=0.0, ph=0.0):
        vs, fs = [], []
        for r, z in prof:
            for i in range(n):
                a = 2 * math.pi * i / n + ph; rr = r * (1 - depth * (1 - abs(math.sin(a * ribs / 2)))) if ribs else r
                vs.append((x + math.cos(a) * rr, f + math.sin(a) * rr, z))
        for j in range(len(prof) - 1):
            for i in range(n): k = (i + 1) % n; fs.append((j * n + i, (j + 1) * n + i, (j + 1) * n + k, j * n + k))
        fs.append(tuple(range(n))); fs.append(tuple(reversed(range((len(prof) - 1) * n, len(prof) * n))))
        s.raw(m, vs, fs, smooth)
    def cyl(s, m, x, f, r, z0, z1, r2=None, n=36): s.lathe(m, x, f, [(r, z0), (r if r2 is None else max(r2, .0005), z1)], n)
    def dome(s, m, x, f, r, z0, h, tip=0.0, ribs=0, n=48, depth=.07, bulge=0.0):
        pr = []
        for i in range(15):
            t = i / 14 * math.pi / 2; w = math.cos(t) * (1 + bulge * math.sin(2 * t)); pr.append((max(.0006, r * w), z0 + h * (math.sin(t) * (1 - tip) + tip * (i / 14) ** 3)))
        s.lathe(m, x, f, pr, max(n, ribs * 6), True, ribs, depth)
    def finial(s, x, f, z, h=.09): s.cyl('gold', x, f, .0042, z - .01, z + h, .0015, 8); s.dome('gold', x, f, .009, z + h * .2, .015, n=12); s.dome('gold', x, f, .0065, z + h * .55, .011, n=12)
    def gable(s, roof, wall, x, f, p, q, z0, h, rise, axis, over=.018, th=.014):
        s.box(wall, x, f, p, q, z0, h)
        def P(u, w, z): return (x + u, f + w, z) if axis == 'x' else (x + w, f + u, z)
        L, W = (p, q) if axis == 'x' else (q, p)
        tri = [P(-L, -W, h), P(-L, W, h), P(-L, 0, h + rise), P(L, -W, h), P(L, W, h), P(L, 0, h + rise)]; s.raw(wall, tri, [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)])
        lo = rise / W * over
        for sg in (-1, 1):
            e = sg * (W + over); vs = [P(-L - over, e, h - lo), P(L + over, e, h - lo), P(L + over, 0, h + rise), P(-L - over, 0, h + rise)]
            s.raw(roof, vs + [(a, b, c + th) for a, b, c in vs], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    def hip(s, m, x, f, p, q, z0, prof, over=.012):
        pr = [(1, 0)] + prof; vs = []; fs = []
        for k, z in pr:
            k = k if isinstance(k, tuple) else (k, k); a, b = (p + over) * k[0], (q + over) * k[1]
            vs += [(x - a, f - b, z0 + z), (x + a, f - b, z0 + z), (x + a, f + b, z0 + z), (x - a, f + b, z0 + z)]
        for j in range(len(pr) - 1):
            for i in range(4): k = (i + 1) % 4; fs.append((j * 4 + i, j * 4 + 4 + i, j * 4 + 4 + k, j * 4 + k))
        fs += [(0, 1, 2, 3), tuple(len(vs) - 1 - i for i in range(4))]; s.raw(m, vs, fs)
    def cren(s, m, x, f, p, q, z, w=.022, h=.032, th=.012, gap=None):
        s.box(m, x, f, p + .004, q + .004, z - .012, z + .003)  # silme
        for sg in (-1, 1):
            n = max(2, round(p / w / 2));
            for i in range(n + 1): u = -p + w * .5 + (2 * p - w) * i / n; s.box(m, x + u, f + sg * (q - th * .5), w * .5, th * .5, z, z + h)
            n = max(2, round(q / w / 2))
            for i in range(1, n): u = -q + w * .5 + (2 * q - w) * i / n; s.box(m, x + sg * (p - th * .5), f + u, th * .5, w * .5, z, z + h)
    def rcren(s, m, x, f, r, z, n=12, h=.034):
        s.lathe(m, x, f, [(r, z - .03), (r + .008, z - .012), (r + .008, z)], 36)
        for i in range(n):
            a = 2 * math.pi * (i + .5) / n; ca, sa = math.cos(a), math.sin(a); w = r * math.pi / n * .56; t0, t1 = r - .008, r + .008
            pts = [(x + ca * t - sa * u, f + sa * t + ca * u) for t, u in ((t0, -w), (t1, -w), (t1, w), (t0, w))]
            s.raw(m, [(a1, b1, z) for a1, b1 in pts] + [(a1, b1, z + h) for a1, b1 in pts], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    def tower(s, m, x, f, r, z1, n=12, z0=0, taper=.93): s.lathe(m, x, f, [(r * 1.12, z0), (r * 1.02, z0 + .05), (r * taper, z1 - .03)], 36); s.rcren(m, x, f, r * taper, z1, n)
    def arch(s, m, face, u, z, w, h, out=.004, pointed=False, round_=True):
        # face: (x, f, yön) duvar düzlemi; u duvar boyunca
        x, f, d = face; prof = [(-w, z), (w, z)]
        if round_:
            c = z + h - w * (1.5 if pointed else 1.0)
            for i in range(9):
                t = math.pi * i / 8
                prof.append((w * math.cos(t), c + (w * 1.5 * math.sin(t) ** .8 if pointed else w * math.sin(t))))
        else: prof += [(w, z + h), (-w, z + h)]
        def P(a, o): return {'f': (x + a, f + o), 'b': (x - a, f - o), 'r': (x + o, f - a), 'l': (x - o, f + a)}[d]
        n = len(prof); vs = [(*P(a + u, -.01), b) for a, b in prof] + [(*P(a + u, out), b) for a, b in prof]
        s.raw(m, vs, [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
    def wins(s, x, f, p, q, z, h, w, nf, ns, frame='cream', pointed=False, round_=True, sides='flrb', mat='glass', margin=.82):
        for d in sides:
            L, n = (p, nf) if d in 'fb' else (q, ns); face = {'f': (x, f + q, 'f'), 'b': (x, f - q, 'b'), 'r': (x + p, f, 'r'), 'l': (x - p, f, 'l')}[d]
            for i in range(n):
                u = 0 if n == 1 else -L * margin + 2 * L * margin * i / (n - 1)
                if frame: s.arch(frame, face, u, z - .006, w + .007, h + .014, .003, pointed, round_)
                s.arch(mat, face, u, z, w, h, .005, pointed, round_)
    def column(s, m, x, f, r, z0, z1, cap=True):
        s.box(m, x, f, r * 1.5, r * 1.5, z0, z0 + r * .6); s.lathe(m, x, f, [(r * 1.15, z0 + r * .6), (r, z0 + r * 1.6), (r * .85, z1 - r * 1.6), (r * 1.3, z1 - r * .7)], 16); s.box(m, x, f, r * 1.5, r * 1.5, z1 - r * .7, z1)
    def plaza(s, r=.70, m='pave'):
        s.raw('yard' if m == 'pave' else 'yard2', [(-.82, -.82, .004), (.82, -.82, .004), (.82, .82, .004), (-.82, .82, .004)], [(0, 1, 2, 3)])  # kenarı çimene karışan meydan
    def build(s, coll=None):
        for (mat, smooth), (v, f, _) in s.p.items():
            me = bpy.data.meshes.new(mat); me.from_pydata(v, [], f); me.validate(); me.update()
            o = bpy.data.objects.new(mat, me); bpy.context.collection.objects.link(o); me.materials.append(M(mat))
            import bmesh
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
            o.rotation_euler[2] = s.rot
            if smooth:
                for p in me.polygons: p.use_smooth = True
                try: me.set_sharp_from_angle(angle=math.radians(38))
                except Exception: pass
            elif s.bevel and mat not in ('glass',):
                b = o.modifiers.new('b', 'BEVEL'); b.width = s.bevel; b.segments = 1; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40)

# ---------------------------------------------------------------- sahne
def reset(theme):
    global T
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); T = THEMES[theme]
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles
    pr = bpy.context.preferences.addons['cycles'].preferences
    for dev in ('HIP', 'OPTIX', 'CUDA', 'ONEAPI'):
        try:
            pr.compute_device_type = dev; pr.get_devices()
            on = [d for d in pr.devices if d.type == dev]
            if on:
                for d in pr.devices: d.use = d.type == dev
                cy.device = 'GPU'; break
        except Exception: pass
    cy.samples = int(os.environ.get('SPP', 128)); cy.use_denoising = True; cy.max_bounces = 6; cy.transparent_max_bounces = 24; cy.adaptive_threshold = .015
    try: cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .95 if T['night'] else .35
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.use_persistent_data = True
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*T['sky'], 1); bg.inputs[1].default_value = T['skyE']
    l = bpy.data.lights.new('sun', 'SUN'); l.color = T['sun']; l.energy = T['sunE']; l.angle = math.radians(1.6); o = bpy.data.objects.new('sun', l); sc.collection.objects.link(o)
    # güneş soldan ve önden
    e = math.radians(T['elev']); d = Vector((-.80, -.60, 0)).normalized() * math.cos(e) + Vector((0, 0, math.sin(e))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return sc

def catcher(size=8):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0)); p = bpy.context.object; p.is_shadow_catcher = True; p.name = 'catcher'
    m, k = newmat('c'); k.finish(T['g'][0], 1.0); p.data.materials.append(m); return p

def camera(w, h, up, ppu=PPU, cx=0.0):
    """Dünya merkezi görüntünün altından (h-up) yukarıda kalacak biçimde w×h birimlik ekran karesi"""
    sc = bpy.context.scene; c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o
    c.ortho_scale = max(w, h); sc.render.resolution_x = round(w * ppu); sc.render.resolution_y = round(h * ppu)
    o.rotation_euler = (PITCH, 0, 0); fwd = Vector((0, math.sin(PITCH), -math.cos(PITCH))); upv = Vector((0, math.cos(PITCH), math.sin(PITCH)))
    o.location = -fwd * 12 + upv * (up - h / 2) + Vector((cx, 0, 0)); c.clip_end = 60; return o

def render(path):
    sc = bpy.context.scene; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
