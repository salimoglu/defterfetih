import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from halls import *
import lib, json, time, traceback
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
MASTS = {}
def make(theme, what):
    kind, _, arg = what.partition(':'); reset(theme); nm = theme + '-' + what.replace(':', '-')
    def shot(w, h, up, ppu=PPU, e=.0): camera(w + e, h, up, ppu, e / 2); render(os.path.join(OUT, nm + '.png'))   # up: merkezin üstünde kalan pay
    col, kis = theme == 'col', theme == 'kis'; tree = palm if col else pine if kis else oak
    if kind == 'hall': catcher(); hall(arg); return shot(2.7, 2.9, 1.62, e=1.0)
    if kind == 'peak':
        i = int(arg); catcher(); h = heights('peak' + arg, lambda: peak_h([3, 8, 14, 21, 29][i], H=1.02)); terrain(h, .80, 'rockpk'); return shot(1.9, 1.8, 1.08, e=.7)
    if kind == 'pkale':
        catcher(); h = heights('pk', lambda: peak_h(5, plateau=.52, H=.62)); terrain(h, .74, 'crag'); g = Geo(1, bevel=.0025); MASTS['pkale'] = castle(g, .565, False, .82); g.build(); rng = np.random.default_rng(8)
        for i in range(9): a = rng.uniform(0, 6.28); r = rng.uniform(.52, .66); x, y = math.cos(a) * r, math.sin(a) * r; (palm if col else pine)(x, y, rng.uniform(.11, .18), i, zat(h, .74, x, y) - .015)
        return shot(1.9, 2.0, 1.24, e=.7)
    if kind == 'kale':
        catcher(); g = Geo(1, bevel=.0025); MASTS['kale'] = castle(g, 0, False, 1.12); g.cyl('gravel', 0, 0, .52, -.02, .006, .50, 48); g.build(); return shot(1.5, 1.6, .95, e=.7)
    if kind == 'alamut':
        catcher(); h = heights('al', lambda: peak_h(11, N=360, plateau=.56, H=.86)); terrain(h, 1.02, 'crag'); g = Geo(1, bevel=.0025); MASTS['alamut'] = alamut(g, .79, 1.12); g.build(); rng = np.random.default_rng(5)
        for i in range(26): a = rng.uniform(0, 6.28); r = rng.uniform(.72, .95); x, y = math.cos(a) * r, math.sin(a) * r; (palm if col else pine)(x, y, rng.uniform(.13, .22), i, zat(h, 1.02, x, y) - .015)
        return shot(2.4, 2.8, 1.85, e=1.3)
    if kind == 'lake': lake([(r, c) for r in (0, 1) for c in (0, 1) if arg != f'{r}{c}']); return shot(2.9, 2.9 * KY, 1.45 * KY)
    if kind == 'tree':
        i = int(arg); catcher(3); h = [.42, .36, .40, .34, .30, .26][i]
        if col: (palm if i < 4 else oak)(0, 0, h * (1.1 if i < 4 else .55), 60 + i)
        elif kis: pine(0, 0, h * 1.1, 60 + i)
        else: (oak if i < 3 else pine)(0, 0, h * (1 if i < 3 else 1.35), 60 + i)
        return shot(.7, .8, .50, e=.4)
    if kind == 'rock': catcher(3); rng = np.random.default_rng(int(arg)); stones([(rng.uniform(-.13, .13), rng.uniform(-.1, .1)) for _ in range(6)], rng.uniform(.02, .075, 6), int(arg)); return shot(.8, .7, .40)
    if kind == 'koy':
        catcher(3); g = Geo(1, bevel=.002); r = {'kis': 'slate', 'col': 'sand'}.get(theme, 'tile'); w = 'sand' if col else 'cream'
        for x, f, p, q, h, ax in ([(-.17, -.10, .075, .05, .085, 'x'), (.10, -.14, .05, .075, .09, 'y'), (-.06, .10, .085, .05, .08, 'x'), (.19, .08, .05, .065, .08, 'y')] if arg == '0' else [(0, -.05, .10, .055, .10, 'x'), (-.18, .10, .05, .07, .08, 'y'), (.17, .09, .07, .045, .075, 'x')]):
            if col: g.box(w, x, f, p, q, 0, h); g.box(w, x, f, p + .004, q + .004, h, h + .006); g.dome('cream', x, f, min(p, q) * .7, h, .04, n=20)
            else: g.gable(r, w, x, f, p, q, 0, h, .06, ax, .014)
            g.wins(x, f, p, q, .035, .028, .008, 3, 2, None, round_=False); g.box('wood', x + p * .3, f + q, .010, .003, 0, .045)
        g.build(); tree(-.02, .02, .17, 5); tree(.02, -.19, .15, 6); return shot(.9, .8, .50, e=.2)
    if kind == 'ground':
        S = 9.0; bpy.ops.mesh.primitive_plane_add(size=12); bpy.context.object.data.materials.append(lib.M('ground')); ground_cover(-5, 5, -5, 5, 5200, 2)
        rng = np.random.default_rng(4); n = 150; stones([(rng.uniform(-4.6, 4.6), rng.uniform(-4.6, 4.6)) for _ in range(n)], rng.uniform(.008, .028, n), 9); return shot(S, S * KY, S * KY / 2, 128)
_make = make
def make(theme, what):
    if not what.startswith('tok:'): return _make(theme, what)
    reset(theme); g = Geo(1, bevel=.004); star = what == 'tok:joker'; T_ = lambda v: v
    def disc(m, prof, n=64):  # ekseni kameraya bakan döner cisim: (yarıçap, derinlik)
        vs = [(math.cos(TAU * i / n) * r, q, math.sin(TAU * i / n) * r) for r, q in prof for i in range(n)]; fs = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(prof) - 1) for i in range(n)]; g.raw(m, vs, fs + [tuple(range(n)), tuple((len(prof) - 1) * n + i for i in range(n))], True)
    def slab(m, pts, q0, q1): n = len(pts); g.raw(m, [(x, q0, z) for x, z in pts] + [(x, q1, z) for x, z in pts], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
    if star:
        disc('coin', [(.27, -.035), (.30, -.02), (.30, .02), (.27, .035), (.255, .035), (.245, .018), (.001, .018)]); slab('felt', [(math.sin(TAU * i / 10) * (.19 if i % 2 == 0 else .082), math.cos(TAU * i / 10) * (.19 if i % 2 == 0 else .082)) for i in range(10)], .01, .045)
    else:
        for s in (-1, 1):
            c, q = math.cos(.78), math.sin(.78) * s; R = lambda x, z: (x * c + z * q, z * c - x * q)
            slab('steel', [R(*p) for p in ((-.026, -.12), (.026, -.12), (.024, .35), (0, .42), (-.024, .35))], -.07 + s * .012, -.05 + s * .012); slab('gold', [R(*p) for p in ((-.085, -.15), (.085, -.15), (.085, -.12), (-.085, -.12))], -.08 + s * .012, -.04 + s * .012); slab('wood', [R(*p) for p in ((-.016, -.27), (.016, -.27), (.016, -.15), (-.016, -.15))], -.075 + s * .012, -.045 + s * .012); slab('gold', [R(*p) for p in ((-.03, -.30), (.03, -.30), (.03, -.265), (-.03, -.265))], -.08 + s * .012, -.04 + s * .012)
        disc('red', [(.21, -.03), (.21, .0), (.17, .035), (.10, .062), (.001, .07)]); disc('gold', [(.215, -.03), (.23, -.015), (.23, .012), (.215, .022), (.195, .02)]); disc('gold', [(.075, .05), (.07, .085), (.04, .11), (.001, .12)])
        for i in range(8): a = TAU * i / 8; slab('gold', [(math.cos(a) * r - math.sin(a) * w, math.sin(a) * r + math.cos(a) * w) for r, w in ((.07, -.012), (.205, -.007), (.205, .007), (.07, .012))], .02, .058 if False else .05)
    g.build(); w = bpy.context.scene.world.node_tree; tc = w.nodes.new('ShaderNodeTexCoord'); sk = w.nodes.new('ShaderNodeTexGradient'); w.links.new(tc.outputs['Generated'], sk.inputs[0]); rp = w.nodes.new('ShaderNodeValToRGB'); w.links.new(sk.outputs[0], rp.inputs[0]); rp.color_ramp.elements[0].color = (.12, .08, .05, 1); rp.color_ramp.elements[1].color = (1.6, 1.4, 1.1, 1); w.links.new(rp.outputs[0], w.nodes['Background'].inputs[0])
    sc = bpy.context.scene; c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = .9; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; o.location = (0, -6, 1.6); o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x = sc.render.resolution_y = 180; render(os.path.join(OUT, what.replace(':', '-') + '.png'))
a = sys.argv[sys.argv.index('--') + 1:]
for w in a[1:]:
    for t in a[0].split(','):
        s = time.time()
        try: make(t, w); print('YAPILDI', t, w, round(time.time() - s, 1), flush=True)
        except Exception: print('HATA', t, w); traceback.print_exc()
if MASTS:
    p = os.path.join(HERE, 'masts.json'); d = json.load(open(p)) if os.path.exists(p) else {}; d.update(MASTS); json.dump(d, open(p, 'w'))
