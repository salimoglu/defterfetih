import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from halls import *
import lib
OUT = os.path.join(HERE, 'out')
LOOK = {  # güneş yönü (x, y, yükseklik°), gücü; ufuk, tepe, bulut, sis rengi ve mesafesi
  'bahar': dict(sun=(-.95, -.25, 24), e=5.2, col=(1, .82, .58), hor=(1.05, .88, .70), zen=(.10, .27, .66), cl=(1.5, 1.25, 1.0), fog=(.52, .60, .68), d=42, sky=.75, exp=.15),
  'col': dict(sun=(-.95, -.12, 15), e=5.6, col=(1, .62, .32), hor=(1.5, .72, .30), zen=(.30, .28, .46), cl=(1.7, .85, .50), fog=(.95, .52, .28), d=26, sky=.7, exp=.05),
  'kis': dict(sun=(-.95, -.3, 22), e=3.6, col=(1, .86, .70), hor=(.95, .90, .90), zen=(.13, .28, .58), cl=(1.25, 1.2, 1.2), fog=(.60, .68, .82), d=34, sky=.8, exp=.0),
  'gece': dict(sun=(-.8, .35, 34), e=1.5, col=(.55, .70, 1), hor=(.085, .13, .26), zen=(.010, .018, .055), cl=(.10, .14, .25), fog=(.045, .075, .16), d=22, sky=.35, exp=.95),
}
def world(k, theme):
    w = bpy.context.scene.world; t = w.node_tree; t.nodes.clear(); n = Nodes.__new__(Nodes); n.t = t; out = t.nodes.new('ShaderNodeOutputWorld')
    g = n.n('TexCoord').outputs['Generated']; x = n.n('SeparateXYZ', {0: g}).outputs; z = n.math('MAXIMUM', x[2], 0.0)
    c = n.mix(n.ramp(z, .0, .30), k['hor'], k['zen']); iz = n.math('DIVIDE', 1.0, n.math('ADD', z, .16)); v = n.n('CombineXYZ', {0: n.math('MULTIPLY', x[0], iz), 1: n.math('MULTIPLY', x[1], iz), 2: 3.7}).outputs[0]
    f = n.n('TexNoise', {'Vector': v, 'Scale': 1.1, 'Detail': 9, 'Roughness': .58, 'Distortion': .25}).outputs[0]; c = n.mix(n.math('MULTIPLY', n.ramp(f, .47, .70), n.ramp(z, .015, .10, 0, .9)), c, k['cl'])
    if theme == 'gece':
        vo = n.n('TexVoronoi', {'Vector': g, 'Scale': 170}).outputs; st = n.math('MULTIPLY', n.ramp(vo[0], .02, .075, 1, 0), n.ramp(f, .42, .52, 1, 0)); c = n.mix(st, c, (1.6, 1.7, 2.0))
    a = n.n('Background', {'Color': (*L()['sky'], 1), 'Strength': k['sky']}); b = n.n('Background', {'Color': c, 'Strength': 1.0})
    t.links.new(n.n('MixShader', {0: n.n('LightPath').outputs[0], 1: a, 2: b}).outputs[0], out.inputs[0])
def fog(k):
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        t = m.node_tree; o = next((q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'), None)
        if not o or not o.inputs[0].links: continue
        n = Nodes.__new__(Nodes); n.t = t; src = o.inputs[0].links[0].from_socket; d = n.n('CameraData').outputs['View Distance']
        f = n.math('SUBTRACT', 1.0, n.math('POWER', 2.718, n.math('DIVIDE', n.math('MULTIPLY', n.math('MAXIMUM', n.math('SUBTRACT', d, 7.0), 0.0), -1.0), k['d'])))
        t.links.new(n.n('MixShader', {0: f, 1: src, 2: n.n('Emission', {'Color': (*k['fog'], 1), 'Strength': 1.0})}).outputs[0], o.inputs[0])
def build(theme):
    sc = reset(theme); lib.T = THEMES[theme]; k = LOOK[theme]; col, kis = theme == 'col', theme == 'kis'; sc.render.film_transparent = False
    s = bpy.data.objects['sun']; s.data.energy = k['e']; s.data.color = k['col']; e = math.radians(k['sun'][2]); s.rotation_euler = (Vector((k['sun'][0], k['sun'][1], 0)).normalized() * math.cos(e) + Vector((0, 0, math.sin(e)))).to_track_quat('Z', 'Y').to_euler(); s.data.angle = math.radians(1.2)
    MATS['crag'] = rockmat('crag', fade=False, snowline=None if kis else 9)
    h = heights('al', lambda: peak_h(11, N=360, plateau=.56, H=.86)); g = Geo(1, bevel=.0025); S = 1.9
    # kale tepesi: haritadakinin aynısı, daha yüksek kayada
    def hh():
        N = 420; t = np.linspace(-1, 1, N); X, Y = np.meshgrid(t, t); r = np.hypot(X + fbm(X, Y, 1.2, 3) * .34, Y + fbm(X, Y, 1.2, 8) * .34); q = np.clip((r - .30) / .62, 0, 1); rid = fbm(X, Y, 2.0, 12, 7, True)
        z = (1 - q) ** 1.5 * (.86 + .22 * rid * (q > .01)) + .16 * rid * np.clip(1 - np.hypot(X, Y), 0, 1) * (q > .02); cl = np.floor(z * 6 + fbm(X, Y, 3, 4)) / 6; z = z * .7 + cl * .3; ed = np.clip((1 - np.hypot(X, Y)) / .3, 0, 1); z = np.clip(z, 0, None) * ed; z = erode(z / z.max(), 5, 34); z /= z.max()
        r0 = np.hypot(X, Y); m = 1 - np.clip((r0 - .24) / .08, 0, 1); m = m * m * (3 - 2 * m); return z * (1 - m) + .90 * m
    H = heights('sahne', hh); Rk = 2.0; terrain(H * 1.75, Rk, 'crag', 0, 0, -.05); alamut(g, .90 * 1.75 - .06, 1.12); g.build()
    # vadi, tepeler ve sıradağlar
    def gh():
        nx, ny = 900, 900; X, Y = np.meshgrid(np.linspace(-26, 26, nx), np.linspace(-7, 45, ny)); far = np.clip((Y - 5) / 16, 0, 1); far = far * far * (3 - 2 * far)
        z = .10 + fbm(X, Y, .22, 21, 6) * .55 * (1 - np.exp(-((X / 2.6) ** 2 + (Y / 2.6) ** 2) * .5) * .8); side = np.clip((np.abs(X) - 3.5) / 9, 0, 1) * np.clip((Y + 5) / 9, 0, 1); rid = np.clip(fbm(X, Y, .10, 33, 8, True), -.2, 1)
        return z + far * (rid * 6.2 + .3) * (.55 + .45 * np.clip(np.abs(X) / 10, 0, 1)) + side * (rid * 2.4 + .3)
    Z = heights('vadi', gh); ny, nx = Z.shape; X, Y = np.meshgrid(np.linspace(-26, 26, nx), np.linspace(-7, 45, ny)); V = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel()
    m, kk = newmat('vadi'); T = lib.T; A, B = T['rock']; up = kk.up(); x = kk.xyz(); n1 = kk.noise(.9, 8, .65); n2 = kk.noise(6, 8, .7); n3 = kk.noise(30, 6, .7); a, b, d = T['g']
    gr = kk.mix(kk.ramp(n1, .38, .62), a, b); gr = kk.mix(kk.ramp(n2, .5, .7, 0, .7), gr, d); rk = kk.mix(kk.ramp(n2, .35, .65), B, A); rk = kk.mix(kk.ramp(n3, .5, .75, 0, .5), rk, tuple(min(1, v * 1.5) for v in A))
    hz = kk.math('ADD', x[2], kk.math('MULTIPLY', kk.math('SUBTRACT', n1, .5), 1.6)); c = kk.mix(kk.math('MAXIMUM', kk.ramp(kk.math('ADD', up, kk.math('MULTIPLY', kk.math('SUBTRACT', n2, .5), .5)), .62, .84, 1, 0), kk.ramp(hz, 1.2, 2.4)), gr, rk)
    if not col: c = kk.mix(kk.math('MULTIPLY', kk.ramp(hz, *((.1, .5) if kis else (2.5, 3.6))), kk.ramp(kk.math('ADD', up, kk.math('MULTIPLY', kk.math('SUBTRACT', n2, .5), .6)), .5, .75)), c, (.86, .90, .95))
    c = kk.mix(kk.ramp(x[2], -.10, .03, 1, 0), c, (.55, .6, .66) if kis else (.33, .25, .15)); kk.finish(c, .95, kk.bump(kk.math('ADD', n2, kk.math('MULTIPLY', n3, .4)), .10), spec=.15); mesh_np(m, V, np.stack([i, i + 1, i + nx + 1, i + nx], -1), True)
    m, kk = newmat('gol'); n = kk.noise(3.2, 5, .55); nn = kk.noise(14, 4, .5); kk.finish((.22, .33, .40) if kis else tuple(v * .7 for v in T['water']), .16 if kis else .05, kk.bump(kk.math('ADD', n, kk.math('MULTIPLY', nn, .3)), .02 if kis else .045), spec=.6); mesh_np(m, np.array([[-26, -7, -.03], [26, -7, -.03], [26, 14, -.03], [-26, 14, -.03]]), np.array([[0, 1, 2, 3]]))
    # ormanlar: birkaç ağacın kopyaları
    rng = np.random.default_rng(3); prot = []
    for q in range(5):
        before = set(bpy.data.objects); (palm if col else pine if (kis or q < 3) else oak)(0, 0, .30 if col or q < 3 else .24, 70 + q); prot.append([o for o in bpy.data.objects if o not in before])
    def zg(x, y): return Z[min(ny - 1, max(0, int((y + 7) / 52 * (ny - 1)))), min(nx - 1, max(0, int((x + 26) / 52 * (nx - 1))))]
    P = np.stack([rng.uniform(-14, 14, 26000), rng.uniform(-6.6, 14, 26000)], -1); f = fbm(P[:, 0], P[:, 1], .32, 51, 4); P = P[f > (.16 if col else -.02 + .10 * rng.uniform(size=len(P)))][:1300 if col else 6500]; link = bpy.context.collection.objects.link
    for x_, y_ in P:
        r = math.hypot(x_, y_); z = zg(x_, y_)
        if r < 1.96: zz = float(H[int((y_ / Rk + 1) / 2 * 419), int((x_ / Rk + 1) / 2 * 419)]) * 1.75 - .05; z = max(z, zz) if zz < .95 else 99
        if z < .03 or z > 2.0: continue
        s_ = rng.uniform(.55, 1.15);
        for o in prot[rng.integers(5)]: c_ = o.copy(); c_.location = (x_, y_, z - .01); c_.scale = (s_,) * 3; c_.rotation_euler[2] = rng.uniform(0, 6.28); link(c_)
    for pr in prot:
        for o in pr: o.location.z = -50
    world(k, theme); fog(k); sc.view_settings.exposure = k['exp']
def cam(name, w, h, loc, aim, lens, sx=0.0, sy=0.0):
    sc = bpy.context.scene; c = bpy.data.cameras.new('p'); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; o = bpy.data.objects.new('p', c); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.shift_x = sx; c.shift_y = sy; c.clip_end = 200
    sc.camera = o; sc.render.resolution_x = w; sc.render.resolution_y = h; render(os.path.join(OUT, name + '.png'))
a = sys.argv[sys.argv.index('--') + 1:]
for t in a[0].split(','):
    build(t); f = float(a[2]) if len(a) > 2 else 1
    if 'w' in a[1]: cam(t + '-genis', int(1600 * f), int(1000 * f), (0, -7.4, 1.75), (0, 0, 1.45), 34, sx=.19, sy=-.02)
    if 't' in a[1]: cam(t + '-dik', int(900 * f), int(1500 * f), (0, -7.4, 1.75), (0, 0, 1.45), 30, sy=-.19)
    if 'i' in a[1]: cam(t + '-ikon', 1024, 1024, (0, -7.4, 1.5), (0, 0, 1.70), 60)
    print('SAHNE', t, flush=True)
