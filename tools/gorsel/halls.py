from land import *
K = 1.5   # yapı ölçeği
TAU = 2 * math.pi
def minaret(g, x, f, h, r=.026, m='cream', roof='lead', rings=2):
    g.box(m, x, f, r * 1.7, r * 1.7, 0, h * .26); g.lathe(m, x, f, [(r * 1.5, h * .26), (r, h * .32), (r * .94, h * .80)], 20)
    for i in range(rings): z = h * (.80 - i * .2); g.lathe(m, x, f, [(r, z - .03), (r * 1.85, z - .004), (r * 1.85, z + .02), (r * 1.7, z + .02), (r * 1.7, z + .002), (r * .8, z + .002)], 20)
    g.cyl(m, x, f, r * .78, h * .8, h * .93, n=20); g.cyl(roof, x, f, r * .98, h * .93, h * 1.14, .001, 20); g.finial(x, f, h * 1.13, .05)
def ldome(g, x, f, r, z, h, drum=.05, m='lead', w='cream', n=12, **kw):
    g.cyl(w, x, f, r * 1.02, z, z + drum)
    for i in range(n):
        a = TAU * i / n; ca, sa = math.cos(a), math.sin(a); R = r * 1.02 + .002; wd = r * .10; q = [(x + ca * R - sa * u, f + sa * R + ca * u) for u in (-wd, wd)]
        g.raw('glass', [(*q[0], z + drum * .2), (*q[1], z + drum * .2), (*q[1], z + drum * .8), (*q[0], z + drum * .8)], [(0, 1, 2, 3)])
    g.lathe(w, x, f, [(r * 1.02, z + drum - .006), (r * 1.08, z + drum), (r * 1.08, z + drum + .008), (r * .9, z + drum + .008)], 36); g.dome(m, x, f, r, z + drum + .006, h, **kw); g.finial(x, f, z + drum + h, .06)
def colonnade(g, x, f, p, q, z0, z1, nf, ns, r=.013, m='marble', sides='flrb'):
    for d in sides:
        L_, n = (p, nf) if d in 'fb' else (q, ns)
        for i in range(n): u = -L_ + 2 * L_ * i / max(1, n - 1); X, F = {'f': (x + u, f + q), 'b': (x + u, f - q), 'r': (x + p, f + u), 'l': (x - p, f + u)}[d]; g.column(m, X, F, r, z0, z1)

def fatih(g):
    g.plaza(.70); c = 'stone'
    for x in (-.36, .36): g.box(c, x, .36, .21, .02, 0, .15); g.cren(c, x, .36, .21, .02, .15)
    for x in (-.56, .56): g.box(c, x, .02, .02, .33, 0, .15); g.cren(c, x, .02, .02, .33, .15); g.tower(c, x, .36, .045, .22, 9)
    g.box(c, 0, .36, .13, .05, 0, .27); g.cren(c, 0, .36, .13, .05, .27); g.arch('cream', (0, .41, 'f'), 0, 0, .05, .19, .004, True); g.arch('dark', (0, .41, 'f'), 0, 0, .038, .165, .007, True)
    for x in (-.17, .17): g.lathe(c, x, .37, [(.066, 0), (.06, .06), (.056, .30)], 8, False); g.rcren(c, x, .37, .056, .32, 8); g.cyl('lead', x, .37, .058, .325, .55, .001, 8); g.finial(x, .37, .54, .05)
    g.box('cream', .36, -.06, .12, .26, 0, .16); g.wins(.36, -.06, .12, .26, .05, .06, .012, 3, 7, pointed=True)
    for i in range(5): ldome(g, .30, -.26 + i * .10, .042, .16, .045, .02, n=8); g.lathe('cream', .42, -.26 + i * .10, [(.03, .16), (.018, .22), (.018, .30), (.024, .30), (.001, .34)], 12)
    g.box('cream', -.31, -.10, .19, .20, 0, .22); g.wins(-.31, -.10, .19, .20, .12, .06, .012, 6, 6); g.hip('lead', -.31, -.10, .19, .20, .22, [((.25, .3), .11)], .02); ldome(g, -.40, -.02, .055, .24, .06, .03); ldome(g, -.22, -.18, .06, .24, .06, .03)
    g.box('marble', -.02, .13, .115, .085, 0, .02); colonnade(g, -.02, .13, .10, .072, .02, .115, 6, 4, .007); g.box('cream', -.02, .13, .07, .05, .02, .12); g.hip('lead', -.02, .13, .115, .085, .12, [((.3, .2), .07)], .03); g.finial(-.02, .13, .185, .05)
    g.box(c, .02, -.17, .075, .075, 0, .42); g.wins(.02, -.17, .075, .075, .25, .07, .012, 2, 2); g.box('cream', .02, -.17, .085, .085, .42, .435); g.box('cream', .02, -.17, .062, .062, .435, .56); g.wins(.02, -.17, .062, .062, .455, .085, .012, 3, 3, pointed=True)
    g.box('cream', .02, -.17, .075, .075, .56, .572); g.hip('lead', .02, -.17, .066, .066, .572, [(.62, .05), (.28, .17), (.02, .34)], .02); g.finial(.02, -.17, .90, .08)
    return [(-.12, .06, .10), (.16, .20, .11), (-.45, .24, .12), (.18, -.32, .13), (-.2, .23, .09)]
def kanuni(g):
    g.plaza(.72); w = 'stone'; g.box(w, 0, 0, .56, .44, 0, .025)
    for x in (-.30, .30): g.box(w, x, .32, .025, .12, .02, .13)
    g.box(w, 0, .43, .325, .02, .02, .13); g.wins(0, .43, .325, .02, .05, .05, .011, 11, 1, sides='f'); g.box(w, 0, .435, .05, .03, .02, .18); g.arch('dark', (0, .465, 'f'), 0, .02, .02, .11, .005, True)
    for i in range(7): g.dome('lead', -.27 + i * .09, .425, .032, .13, .03, n=16)
    for i in range(2):
        for x in (-.30, .30): g.dome('lead', x, .27 + i * .08, .032, .13, .03, n=16)
    g.cyl('marble', 0, .33, .03, .02, .06, n=8); g.dome('lead', 0, .33, .032, .06, .02, n=16)
    g.box(w, 0, -.05, .36, .27, .02, .20); g.wins(0, -.05, .36, .27, .05, .05, .011, 11, 9, pointed=True); g.wins(0, -.05, .36, .27, .13, .045, .010, 13, 11, pointed=True); g.box(w, 0, -.05, .367, .277, .20, .21)
    g.box(w, 0, -.05, .25, .245, .21, .27); g.box(w, 0, -.05, .215, .215, .27, .34)
    for x in (-.30, .30):
        for f, r in ((-.24, .045), (-.145, .034), (-.05, .05), (.045, .034), (.14, .045)): ldome(g, x, f, r, .21, r * .8, .018, n=8)
    for s in (-1, 1): ldome(g, 0, -.05 + s * .175, .155, .235, .125, .035, n=16)
    for s in (-1, 1): g.arch(w, (s * .215, -.05, 'r' if s > 0 else 'l'), 0, .22, .17, .25, .02)
    g.wins(0, -.05, .235, .2, .25, .05, .012, 0, 7, sides='lr'); g.wins(0, -.05, .235, .13, .33, .05, .012, 0, 4, sides='lr')
    for x in (-.2, .2):
        for f in (-.25, .15): g.cyl(w, x, f, .035, .27, .40, n=8); g.dome('lead', x, f, .036, .40, .045, n=16)
    ldome(g, 0, -.05, .20, .34, .19, .075, n=24)
    for x in (-.41, .41): minaret(g, x, .20, .80, rings=3)
    for x in (-.33, .33): minaret(g, x, .45, .60, .022)
    return [(-.52, -.25, .13), (.52, -.22, .14), (-.52, 0, .11), (.53, .02, .12), (.0, -.42, .14), (-.25, -.42, .13), (.27, -.41, .13)]
def tent(g, x, f, r, wall, h, m='red', m2='wine', n=16, pole=True):
    P = [(r, 0), (r * .98, wall), (r * 1.12, wall - .018), (r * 1.10, wall + .012), (r * .62, wall + h * .36), (r * .28, wall + h * .70), (r * .02, wall + h)]
    for i in range(n):
        a0, a1 = TAU * i / n, TAU * (i + 1) / n; am = (a0 + a1) / 2
        for A, B in zip(P, P[1:]):
            v = [(x + math.cos(a) * R * (.985 if a == am else 1), f + math.sin(a) * R * (.985 if a == am else 1), z) for R, z in (A, B) for a in (a0, am, a1)]; g.raw(m if i % 2 else m2, v, [(0, 1, 4, 3), (1, 2, 5, 4)])
    g.lathe('gold', x, f, [(r * 1.115, wall - .02), (r * 1.13, wall - .016), (r * 1.115, wall - .012)], 48)
    if pole: g.finial(x, f, wall + h, .07)
def yavuz(g):
    g.plaza(.72, 'gravel'); n = 72
    for i in range(6, n - 5):  # zokak: otağı çeviren kumaş duvar, önü açık
        P = [(math.cos(a) * (.60 + .008 * math.sin(a * 60)), math.sin(a) * (.50 + .008 * math.sin(a * 60))) for a in [TAU * (i + k) / n + math.pi / 2 for k in (0, 1)]]
        g.raw('red' if i % 6 < 3 else 'cloth', [(*P[0], 0), (*P[1], 0), (*P[1], .10), (*P[0], .10)], [(0, 1, 2, 3)])
        if i % 3 == 0: g.cyl('gold', *P[0], .006, 0, .125, n=8)
    q, L0 = .185, .16; N = 40
    def ring(k, z):
        return [(L0 * (1 if math.cos(a) > 0 else -1) * min(1, abs(math.cos(a)) * 3) + math.cos(a) * q * k, -.06 + math.sin(a) * q * k, z) for a in [TAU * i / N for i in range(N)]]
    pr = [(1, 0), (.985, .15), (1.12, .135), (1.10, .17), (.72, .25), (.44, .335), (.20, .42), (.04, .50)]
    for (a, za), (b, zb) in zip(pr, pr[1:]):
        A, B = ring(a, za), ring(b, zb)
        for i in range(N): j = (i + 1) % N; g.raw('wine' if i % 4 < 1 else 'red', [A[i], A[j], B[j], B[i]], [(0, 1, 2, 3)])
    A, B = ring(1.125, .13), ring(1.125, .142)
    for i in range(N): j = (i + 1) % N; g.raw('gold', [A[i], A[j], B[j], B[i]], [(0, 1, 2, 3)])
    g.box('red', 0, -.06, L0, .008, .44, .50); g.box('gold', 0, -.06, L0, .006, .498, .508)
    for x in (-L0, L0): g.finial(x, -.06, .50, .13)
    for x in (-.10, .10): g.cyl('gold', x, .26, .008, 0, .17, n=10)
    g.raw('red', [(-.12, .28, .155), (.12, .28, .155), (.10, .10, .20), (-.10, .10, .20)], [(0, 1, 2, 3)]); g.raw('gold', [(-.12, .28, .135), (.12, .28, .135), (.12, .28, .155), (-.12, .28, .155)], [(0, 1, 2, 3)]); g.raw('dark', [(-.045, .127, 0), (.045, .127, 0), (.045, .127, .12), (-.045, .127, .12)], [(0, 1, 2, 3)]); g.box('wine', 0, .28, .05, .16, .0, .018)
    for x, f, r in ((-.42, .22, .085), (.42, .22, .085), (-.46, -.14, .08), (.46, -.14, .08), (0, -.38, .08)): tent(g, x, f, r, .055, .13, 'cloth', 'felt', 12)
def ship(g, x, f, L_, rot=0, sail='cloth', oars=True):
    W = L_ * .13; n = 14; A = []
    for i in range(n + 1):
        t = i / n * 2 - 1; w = W * (1 - abs(t) ** 2.6) + .002; s = .012 + .055 * abs(t) ** 3 * (1.5 if t < 0 else 1); A.append(((t * L_, -w, s + .02), (t * L_, -w * .55, -.02), (t * L_, w * .55, -.02), (t * L_, w, s + .02)))
    c, s = math.cos(rot), math.sin(rot); tr = lambda v: (x + v[0] * c - v[1] * s, f + v[0] * s + v[1] * c, v[2])
    for a, b in zip(A, A[1:]):
        g.raw('wood', [tr(v) for v in (*a, *b)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)]); g.raw('cream', [tr((v[0], v[1], v[2] - .012)) for v in (a[0], a[3], b[3], b[0])], [(0, 1, 2, 3)])
    for m, r in ((-.15, 1.0), (.4, .75)):
        X, F, _ = tr((m * L_, 0, 0)); H = L_ * .95 * r; g.cyl('wood', X, F, .005, 0, H, n=8); V = []; k = 9
        for i in range(k):
            for j in range(k): u, v = i / (k - 1), j / (k - 1); z = H * (.98 - .72 * v * (1 - .1 * u)); wd = L_ * .62 * r * (.25 + .75 * v); V.append(tr(((m - .12) * L_ + (u - .42) * wd, .02 + .05 * r * math.sin(math.pi * u) * math.sin(math.pi * min(1, v * 1.1)), z)))
        g.raw(sail, V, [(i * k + j, i * k + j + 1, i * k + k + j + 1, i * k + k + j) for i in range(k - 1) for j in range(k - 1)], True)
    if oars:
        for i in range(9):
            for sg in (-1, 1): t = -.6 + i * .15; a, b = tr((t * L_, W * sg, .03)), tr(((t - .06) * L_, W * sg * 2.6, -.012)); g.raw('wood', [a, (a[0] + .005, a[1], a[2] + .004), (b[0] + .005, b[1], b[2]), b], [(0, 1, 2, 3)])
def basin(g, pts, z=.016): g.raw('water', [(x, f, z) for x, f in pts], [tuple(range(len(pts)))])
def barbaros(g):
    g.plaza(.72); W = [(math.cos(TAU * i / 48) * .66, .27 + math.sin(TAU * i / 48) * .30) for i in range(48)]; W = [(x, min(f, math.sqrt(max(0, .69 ** 2 - x * x)))) for x, f in W]
    basin(g, W); d = lambda p, k: (p[0] * k, .27 + (p[1] - .27) * k)
    for i in range(48):
        if 8 < i < 16: continue
        a, b = W[i], W[(i + 1) % 48]; g.raw('stone', [(*a, .036), (*b, .036), (*d(b, 1.06), .036), (*d(a, 1.06), .036), (*a, .0), (*b, .0)], [(0, 1, 2, 3), (0, 1, 5, 4)])
    c = 'stone'; g.box(c, -.30, -.20, .20, .15, 0, .15); g.cren(c, -.30, -.20, .20, .15, .15); g.lathe(c, -.30, -.20, [(.12, .10), (.10, .20), (.092, .44)], 8, False); g.rcren(c, -.30, -.20, .094, .47, 8); g.wins(-.30, -.20, .092, .092, .30, .05, .012, 1, 1); g.cyl('cream', -.30, -.20, .05, .46, .60); g.wins(-.30, -.20, .046, .046, .50, .06, .012, 1, 1); g.dome('copper', -.30, -.20, .056, .60, .06); g.finial(-.30, -.20, .655, .07)
    for x in (-.49, -.11): g.tower(c, x, -.06, .04, .21, 8)
    for i in range(4): x = .06 + i * .135; g.gable('tile', 'cream', x, -.21, .064, .16, 0, .15, .07, 'y', .008); g.arch('dark', (x, -.05, 'f'), 0, 0, .045, .13, .004)
    g.box('cream', .27, -.42, .20, .05, 0, .22); g.wins(.27, -.42, .20, .05, .12, .05, .011, 8, 2); g.hip('tile', .27, -.42, .20, .05, .22, [((.8, .1), .06)], .015)
    ship(g, .10, .26, .30, .10); ship(g, -.40, .22, .13, -.5, oars=False); ship(g, .46, .40, .11, .5, oars=False)
    for x in (.0, .14): g.box('wood', x, .02, .012, .07, .02, .03)
    return [(-.55, -.32, .15), (.58, -.28, .15)]
def selahaddin(g):
    g.plaza(.72); s = 'sand'
    for x in (-.29, .29): g.box(s, x, .38, .22, .026, 0, .20); g.cren(s, x, .38, .22, .026, .20)
    g.box(s, 0, -.34, .50, .026, 0, .20); g.cren(s, 0, -.34, .50, .026, .20)
    for x in (-.52, .52): g.box(s, x, .02, .026, .34, 0, .20); g.cren(s, x, .02, .026, .34, .20)
    for x in (-.52, .52):
        for f in (-.34, .02, .38): g.tower(s, x, f, .072 if f else .055, .30 if f else .27, 11)
    for x in (-.115, .115): g.tower(s, x, .39, .07, .36, 11)
    g.box(s, 0, .38, .07, .045, 0, .27); g.cren(s, 0, .38, .07, .045, .27); g.arch('cream', (0, .425, 'f'), 0, 0, .046, .19, .004, True); g.arch('dark', (0, .425, 'f'), 0, 0, .034, .165, .007, True)
    g.box(s, -.10, -.06, .24, .17, 0, .28); g.wins(-.10, -.06, .24, .17, .05, .15, .020, 7, 5, pointed=True); g.wins(-.10, -.06, .24, .17, .22, .035, .009, 11, 7); g.cren(s, -.10, -.06, .24, .17, .28, .018, .024)
    ldome(g, -.10, -.06, .135, .29, .17, .09, 'copper', s, 16, tip=.18)
    for x, f in ((-.29, -.18), (.09, -.18), (-.29, .06), (.09, .06)): g.dome('copper', x, f, .034, .28, .045, tip=.2, n=20)
    g.box(s, .32, -.12, .10, .13, 0, .17); g.cren(s, .32, -.12, .10, .13, .17, .016, .02); g.wins(.32, -.12, .10, .13, .08, .05, .011, 4, 5, pointed=True)
    minaret(g, .32, -.16, .74, .028, 'cream', 'copper'); return [(-.40, .2, .15), (-.33, .27, .13), (.30, .16, .15), (.40, .24, .13), (.2, .25, .12)]
def ger(g, x, f, r, w, h, big=False):
    g.lathe('felt', x, f, [(r, 0), (r, w), (r * 1.04, w + .004), (r * .80, w + h * .42), (r * .45, w + h * .82), (r * .2, w + h)], 48)
    for z in ([w * .28, w * .62, w * .96] if big else [w * .5]): g.lathe('gold' if big else 'wood', x, f, [(r * 1.004, z), (r * 1.016, z + .003), (r * 1.004, z + .009)], 48)
    g.cyl('wood', x, f, r * .21, w + h - .004, w + h + .012); g.cyl('dark', x, f, r * .16, w + h, w + h + .014); n = 16 if big else 10; e = .004 if big else .0025
    P = [(r * 1.05, w + .006), (r * .805, w + h * .42 + .004), (r * .455, w + h * .82 + .004), (r * .2, w + h + .003)]
    for i in range(n):
        ca, sa = math.cos(TAU * i / n), math.sin(TAU * i / n)
        for (ra, za), (rb, zb) in zip(P, P[1:]): g.raw('wood', [(x + ca * ra - sa * e, f + sa * ra + ca * e, za), (x + ca * ra + sa * e, f + sa * ra - ca * e, za), (x + ca * rb + sa * e, f + sa * rb - ca * e, zb), (x + ca * rb - sa * e, f + sa * rb + ca * e, zb)], [(0, 1, 2, 3)])
    dw, dh = (r * .19, w * .86) if big else (r * .24, w * .85); g.box('wood', x, f + r, dw * 1.25, .012, 0, dh * 1.08); g.box('red', x, f + r + .008, dw, .012, 0, dh)
def cengiz(g):
    g.plaza(.72, 'gravel'); g.cyl('wood', 0, -.04, .36, 0, .045, .35, 48); g.dz = .045; ger(g, 0, -.04, .31, .20, .22, True); g.dz = 0; g.dome('gold', 0, -.04, .055, .475, .05); g.finial(0, -.04, .52, .10)
    for i in range(12): a = TAU * i / 12 + .13; g.cyl('red' if i % 2 else 'gold', math.cos(a) * .336, -.04 + math.sin(a) * .336, .007, .04, .25, n=8)
    for i in range(3): g.box('wood', 0, .33 + i * .02, .08, .012, 0, .04 - i * .012)
    for x in (-.15, .15): g.cyl('wood', x, .42, .007, 0, .36, n=8); g.lathe('dark', x, .42, [(.006, .20), (.028, .22), (.034, .27), (.012, .32)], 16); g.finial(x, .42, .35, .06)
    for x, f, r in ((-.47, .26, .105), (.47, .26, .105), (-.52, -.06, .095), (.52, -.06, .095), (-.36, -.37, .10), (.36, -.37, .10), (0, -.50, .09)): ger(g, x, f, r, .07, .075)
def timur(g):
    g.plaza(.72); g.box('cream', 0, -.16, .40, .22, 0, .24)
    for d in 'flr': g.wins(0, -.16, .40, .22, .03, .15, .030, 9, 5, 'mos2', True, sides=d)
    g.box('mos', 0, -.16, .405, .225, .205, .235); g.cren('cream', 0, -.16, .40, .22, .24, .018, .02)
    g.cyl('mos', 0, -.19, .175, .24, .46); g.cyl('gold', 0, -.19, .178, .44, .452); g.dome('turq', 0, -.19, .19, .455, .30, .2, 28, 168, .09, .12); g.finial(0, -.19, .75, .11)
    for x in (-.45, .45): g.lathe('mos2', x, -.36, [(.045, 0), (.036, .50), (.05, .53), (.05, .55)], 24); g.dome('turq', x, -.36, .036, .55, .065, .2, 14, 84, .1); g.finial(x, -.36, .61, .05)
    H = .56; g.box('mos', -.165, .16, .065, .085, 0, H); g.box('mos', .165, .16, .065, .085, 0, H); g.box('mos', 0, .16, .10, .085, .42, H); g.box('mos2', 0, .105, .10, .02, 0, .44)
    pr = [(-.10 + .20 * i / 12, .27 + .15 * (1 - abs(2 * i / 12 - 1) ** 1.9)) for i in range(13)]
    for (x0, z0), (x1, z1) in zip(pr, pr[1:]): g.raw('mos', [(x0, .245, z0), (x1, .245, z1), (x1, .245, .43), (x0, .245, .43), (x0, .12, z0), (x1, .12, z1), (x1, .12, .43), (x0, .12, .43)], [(0, 1, 2, 3), (0, 4, 5, 1)]); g.raw('gold', [(x0, .248, z0), (x1, .248, z1), (x1, .248, z1 + .012), (x0, .248, z0 + .012)], [(0, 1, 2, 3)])
    g.arch('dark', (0, .125, 'f'), 0, 0, .038, .17, .006, True); g.arch('glass', (0, .125, 'f'), 0, .24, .03, .09, .005, True)
    g.box('gold', 0, .16, .234, .089, H - .008, H + .006); g.cren('mos2', 0, .16, .23, .085, H + .006, .018, .022)
    for x in (-.262, .262): g.lathe('mos2', x, .20, [(.05, 0), (.036, .05), (.032, .60), (.044, .63), (.044, .65)], 24); g.dome('turq', x, .20, .034, .65, .06, .2, 14, 84, .1); g.finial(x, .20, .705, .05)
    g.raw('water', [(-.06, .33, .018), (.06, .33, .018), (.06, .60, .018), (-.06, .60, .018)], [(0, 1, 2, 3)])
    for x in (-.068, .068): g.box('marble', x, .465, .008, .14, 0, .024)
    return [(-.36, .22, .14), (.36, .22, .14), (-.22, .42, .12), (.22, .42, .12), (-.44, .06, .13), (.44, .06, .13)]
def iskender(g):
    g.plaza(.72); m = 'marble'
    for i in range(4): g.box(m, 0, .02, .44 - i * .02, .40 - i * .02, i * .018, (i + 1) * .018)
    z = .072; g.box('cream', 0, -.02, .28, .25, z, .33); colonnade(g, 0, .02, .345, .305, z, .33, 8, 9, .017); g.box(m, 0, .232, .062, .004, z, .255); g.box('dark', 0, .236, .046, .003, z, .24)
    g.box(m, 0, .02, .365, .325, .33, .352); g.box('red', 0, .02, .360, .320, .352, .372); g.box(m, 0, .02, .372, .332, .372, .386)
    for i in range(15): g.box(m, -.34 + i * .0486, .34, .010, .003, .353, .371)
    for i in range(13):
        for s in (-1, 1): g.box(m, s * .36, -.28 + i * .05, .003, .010, .353, .371)
    g.gable('tile', m, 0, .02, .35, .31, .386, .388, .125, 'y', .022); g.raw('red', [(-.27, .3315, .396), (.27, .3315, .396), (0, .3315, .488)], [(0, 1, 2)]); g.dome('gold', 0, .333, .03, .40, .05)
    for x in (-.10, .10, -.17, .17): g.dome('gold', x, .333, .015, .398, .03, n=16)
    for x, zz in ((-.36, .39), (0, .51), (.36, .39)): g.finial(x, .335, zz, .09)
    for x in (-.52, .52):
        g.box(m, x, .32, .045, .045, 0, .10); g.box('gold', x, .32, .018, .045, .10, .115); g.lathe('gold', x, .32, [(.02, .115), (.026, .16), (.014, .20), (.02, .225), (.001, .25)], 16)
        g.box('cream', x, -.16, .07, .22, 0, .14); colonnade(g, x - math.copysign(.085, x), -.16, 0, .21, 0, .14, 1, 8, .008, sides='l'); g.gable('tile', 'cream', x - math.copysign(.015, x), -.16, .09, .225, .14, .142, .05, 'y', .008)
    return [(-.42, .50, .13), (.42, .50, .13), (-.60, .12, .12), (.60, .12, .12)]
def sezar(g):
    g.plaza(.72); m = 'marble'; g.box(m, 0, -.16, .50, .235, 0, .03); g.box(m, 0, -.16, .47, .20, .03, .20)
    for d in 'flr': g.wins(0, -.16, .47, .20, .04, .12, .028, 11, 5, m, sides=d, mat='dark')
    colonnade(g, 0, -.16, .475, .205, .03, .185, 12, 6, .009); g.box(m, 0, -.16, .485, .215, .185, .205); g.hip('tile', 0, -.16, .475, .205, .205, [((.80, .62), .055)], .012); g.box('cream', 0, -.16, .37, .115, .20, .36); g.wins(0, -.16, .37, .115, .285, .055, .014, 11, 4); g.gable('tile', 'cream', 0, -.16, .38, .125, .36, .362, .085, 'x', .015)
    for x in (-.39, .39): g.finial(x, -.16, .44, .06)
    g.box(m, -.105, .30, .045, .05, 0, .24); g.box(m, .105, .30, .045, .05, 0, .24); g.box(m, 0, .30, .15, .05, .20, .33); g.box('dark', 0, .30, .059, .02, 0, .2)
    for i in range(12):
        a0, a1 = [math.pi * (i + k) / 12 for k in (0, 1)]; g.raw(m, [(math.cos(a) * r, .353, .135 + math.sin(a) * r) for a, r in ((a0, .055), (a1, .055), (a1, .072), (a0, .072))], [(0, 1, 2, 3)])
    g.box(m, 0, .30, .162, .062, .232, .246); g.box(m, 0, .30, .160, .060, .33, .342); g.box('gold', 0, .351, .10, .002, .262, .315)
    for x in (-.14, -.085, .085, .14): g.column(m, x, .365, .010, 0, .23)
    for x in (-.04, -.014, .014, .04): g.lathe('gold', x, .33, [(.012, .342), (.014, .37), (.007, .385), (.010, .40), (.001, .41)], 10)
    g.lathe('gold', 0, .28, [(.022, .342), (.022, .375), (.010, .40), (.013, .43), (.001, .45)], 12)
    for x in (-.40, .40):
        for i in range(3): g.box(m, x, .27, .055 - i * .012, .055 - i * .012, i * .025, (i + 1) * .025)
        g.lathe(m, x, .27, [(.028, .075), (.024, .10), (.020, .42), (.030, .44)], 24); g.box(m, x, .27, .032, .032, .44, .456)
        for i in range(9): z = .11 + i * .034; g.lathe('cream', x, .27, [(.0225, z), (.0245, z + .006), (.0222, z + .012)], 24)
        g.lathe('gold', x, .27, [(.012, .456), (.022, .48), (.016, .51), (.009, .52), (.001, .535)], 14)
        for s in (-1, 1): g.raw('gold', [(x, .27, .49), (x + s * .055, .262, .535), (x + s * .05, .262, .50), (x + s * .02, .27, .475)], [(0, 1, 2, 3)])
    return [(-.55, .1, .15), (.55, .1, .15), (-.24, .46, .13), (.24, .46, .13)]
def hannibal(g):
    g.plaza(.72); R = lambda r, a: (math.cos(a) * r, math.sin(a) * r)
    basin(g, [R(.56, TAU * i / 72) for i in range(72)]); n = 40; da = math.pi / n
    for i in range(n):  # dış halka: sütunlu gemi gözleri
        a = TAU * (i + .5) / n + math.pi / 2
        if abs(math.atan2(math.cos(a), math.sin(a))) < .20: continue
        def quad(m, r0, r1, z0a, z1a, z0b, z1b):
            v = [(*R(r0, a - da), z0a), (*R(r0, a + da), z0a), (*R(r1, a + da), z0b), (*R(r1, a - da), z0b), (*R(r0, a - da), z1a), (*R(r0, a + da), z1a), (*R(r1, a + da), z1b), (*R(r1, a - da), z1b)]
            g.raw(m, v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
        quad('stone', .50, .67, 0, .03, 0, .03); quad('dark', .56, .66, .03, .125, .03, .125); quad('cream', .645, .67, 0, .15, 0, .15)
        quad('tile', .505, .60, .125, .14, .165, .18); quad('tile', .60, .685, .165, .18, .135, .15); quad('marble', .508, .53, .115, .128, .115, .128); g.column('marble', *R(.52, a - da), .009, .03, .118)
    g.cyl('stone', 0, 0, .25, 0, .04, n=48)
    for i in range(24): g.column('marble', *R(.225, TAU * i / 24), .008, .04, .13)
    g.cyl('cream', 0, 0, .17, .04, .15); g.lathe('tile', 0, 0, [(.25, .13), (.25, .145), (.13, .20)], 48, False); g.cyl('marble', 0, 0, .125, .17, .31, n=24)
    for i in range(12): a = TAU * i / 12 + .13; ca, sa = math.cos(a), math.sin(a); q = [(ca * .1265 - sa * u, sa * .1265 + ca * u) for u in (-.013, .013)]; g.raw('glass', [(*q[0], .215), (*q[1], .215), (*q[1], .28), (*q[0], .28)], [(0, 1, 2, 3)])
    g.lathe('tile', 0, 0, [(.14, .305), (.14, .318), (.075, .355)], 40, False); g.cyl('marble', 0, 0, .062, .33, .47, n=24)
    for i in range(10): g.column('marble', *R(.078, TAU * i / 10), .006, .345, .465)
    g.lathe('tile', 0, 0, [(.095, .462), (.095, .474), (.001, .56)], 40, False); g.finial(0, 0, .55, .09)
    for x in (-.155, .155): g.tower('stone', x, .60, .05, .25, 9)
    ship(g, -.36, .16, .10, 1.2, oars=False); ship(g, .37, -.05, .10, 1.5, oars=False); ship(g, .02, .43, .12, 1.45, 'red'); ship(g, -.2, -.33, .09, .4, oars=False)
def napolyon(g):
    g.plaza(.74, 'gravel'); c = 'cream'
    def wing(x, f, p, q, h, nf, ns, rise, k=(.9, .45), over=.008):
        g.box(c, x, f, p, q, 0, h); g.wins(x, f, p, q, .03, .075, .012, nf, ns, 'marble', margin=.88); g.wins(x, f, p, q, .145, .06, .011, nf, ns, 'marble', round_=False, margin=.88)
        g.box('marble', x, f, p + .006, q + .006, .118, .126); g.box('marble', x, f, p + .012, q + .012, h - .006, h + .008); g.hip('slate', x, f, p, q, h + .008, [(k, rise), ((k[0] * .97, k[1] * .7), rise + .012)], over)
    wing(0, -.16, .56, .085, .235, 27, 3, .075, (.97, .4))
    for i in range(20):
        x = -.475 + i * .05
        if .13 < abs(x) < .38: g.box('marble', x, -.085, .010, .012, .235, .275); g.box('glass', x, -.072, .006, .003, .243, .268)
    for x in (-.50, .50): wing(x, -.12, .095, .15, .27, 5, 7, .15, (.55, .7)); g.box('tile', x - .05, -.18, .012, .03, .36, .47); g.box('tile', x + .05, -.18, .012, .03, .36, .47)
    for x in (-.25, .25): g.box('tile', x, -.17, .014, .04, .25, .36)
    wing(0, -.13, .135, .125, .34, 5, 4, 0.02, (.95, .95)); g.wins(0, -.13, .135, .125, .25, .055, .011, 5, 4, 'marble', sides='f'); colonnade(g, 0, .008, .115, 0, .12, .24, 6, 1, .008, sides='f'); g.box('marble', 0, .005, .13, .014, .24, .252)
    g.hip('slate', 0, -.13, .125, .115, .355, [(.93, .07), (.72, .14), (.42, .19), (.30, .20)], .01); g.box(c, 0, -.13, .035, .035, .55, .60); g.dome('slate', 0, -.13, .036, .60, .045); g.finial(0, -.13, .64, .10); g.gable('slate', 'marble', 0, .0, .06, .02, .34, .36, .04, 'y', .006)
    for x in (-.36, .36):
        for i in range(2):
            f = .16 + i * .20; g.box('hedge', x, f, .17, .078, 0, .032); g.box('gravel', x, f, .155, .063, 0, .034)
            for u in (-.08, .08): g.box('hedge', x + u, f, .055, .045, 0, .042); g.box('leaf', x + u, f, .035, .026, 0, .048)
        for u in (-.17, 0, .17): g.lathe('hedge', x + u, .26, [(.02, 0), (.026, .02), (.001, .11)], 14)
    g.box('marble', -.075, .30, .026, .035, 0, .17); g.box('marble', .075, .30, .026, .035, 0, .17); g.box('marble', 0, .30, .10, .035, .135, .215); g.box('marble', 0, .30, .108, .043, .16, .17); g.box('marble', 0, .30, .106, .041, .215, .223)
    for x in (-.09, -.052, .052, .09): g.column('tile', x, .345, .007, 0, .16)
    for x in (-.03, -.01, .01, .03): g.lathe('gold', x, .32, [(.009, .223), (.011, .245), (.006, .257), (.001, .275)], 10)
    g.lathe('gold', 0, .29, [(.016, .223), (.008, .27), (.010, .29), (.001, .30)], 12)
    return [(-.62, .16, .10), (.62, .16, .10), (-.58, .34, .10), (.58, .34, .10)]
def jeanne(g):
    g.plaza(.72); c = 'lime'; g.box(c, 0, -.02, .30, .46, 0, .02)
    def bay(x, f, w, h, z=.05): d = (x, f, 'r' if x > 0 else 'l'); g.arch(c, d, 0, z - .008, w + .008, h + .018, .003, True); g.arch('glass', d, 0, z, w, h, .006, True)
    g.box(c, 0, -.06, .215, .32, 0, .17); g.box(c, 0, -.06, .115, .33, .15, .39)
    for s in (-1, 1): g.raw('slate', [(s * .225, -.38, .165), (s * .225, .26, .165), (s * .113, .26, .225), (s * .113, -.38, .225)], [(0, 1, 2, 3)])
    for i in range(8):
        f = -.34 + i * .078; f2 = f + .039
        for s in (-1, 1):
            if abs(f + .10) > .07: bay(s * .215, f, .018, .09); bay(s * .115, f, .018, .12, .245)
            g.box(c, s * .245, f2, .03, .010, 0, .25); g.lathe(c, s * .25, f2, [(.013, .25), (.013, .265), (.001, .33)], 4, False)
            g.raw(c, [(s * .235, f2 - .005, .215), (s * .235, f2 + .005, .215), (s * .114, f2 + .005, .33), (s * .114, f2 - .005, .33), (s * .235, f2 - .005, .24), (s * .235, f2 + .005, .24), (s * .114, f2 + .005, .35), (s * .114, f2 - .005, .35)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 7, 3), (1, 2, 6, 5)])
    g.gable('slate', c, 0, -.06, .115, .33, .38, .39, .17, 'y', .010); g.box(c, 0, -.10, .29, .075, 0, .39); g.gable('slate', c, 0, -.10, .29, .075, .38, .39, .15, 'x', .010)
    for s in (-1, 1):
        bay(s * .29, -.10, .034, .13, .06)
        for f in (-.175, -.025): g.lathe(c, s * .29, f, [(.02, 0), (.018, .42), (.022, .425), (.001, .54)], 8, False)
    g.lathe(c, 0, -.39, [(.20, 0), (.20, .17), (.115, .22), (.115, .37)], 14, False); g.lathe('slate', 0, -.39, [(.125, .37), (.001, .54)], 14, False); g.lathe('lead', 0, -.10, [(.03, .52), (.026, .60), (.001, .82)], 8, False); g.finial(0, -.10, .80, .06)
    g.box(c, 0, .30, .235, .075, 0, .40)
    for x in (-.155, 0, .155):
        w = .05 if x else .062; h = .19 if x else .235; g.gable(c, c, x, .385, w + .014, .02, 0, h * .8, h * .5, 'y', .002)
        for i in range(4): g.arch(c if i % 2 == 0 else 'cream', (x, .404, 'f'), 0, 0, w * (1 - i * .16), h * (1 - i * .10), .002 + i * .0012, True)
        g.arch('dark', (x, .404, 'f'), 0, 0, w * .36, h * .62, .009, True)
    y = .378; zc = .315; g.raw('glass', [(0, y, zc)] + [(math.cos(TAU * i / 32) * .062, y, zc + math.sin(TAU * i / 32) * .062) for i in range(32)], [(0, i + 1, (i + 1) % 32 + 1) for i in range(32)])
    for i in range(12):
        a = TAU * i / 12; ca, sa = math.cos(a), math.sin(a); e = .0032; g.raw(c, [(-sa * e + ca * .012, y + .003, zc + ca * e + sa * .012), (sa * e + ca * .012, y + .003, zc - ca * e + sa * .012), (sa * e + ca * .064, y + .003, zc - ca * e + sa * .064), (-sa * e + ca * .064, y + .003, zc + ca * e + sa * .064)], [(0, 1, 2, 3)])
    for r in (.066, .034):
        for i in range(32): a0, a1 = [TAU * (i + k) / 32 for k in (0, 1)]; g.raw(c, [(math.cos(a) * q, y + .004, zc + math.sin(a) * q) for a, q in ((a0, r - .005), (a1, r - .005), (a1, r + .005), (a0, r + .005))], [(0, 1, 2, 3)])
    g.box(c, 0, .30, .245, .083, .40, .41); g.box(c, 0, .30, .235, .073, .41, .475); g.box(c, 0, .30, .245, .083, .475, .484)
    for i in range(15): g.arch('dark', (-.225 + i * .0322, .373, 'f'), 0, .418, .009, .045, .002, True)
    for x in (-.155, .155):
        g.box(c, x, .30, .070, .066, .48, .70); g.wins(x, .30, .070, .066, .505, .16, .017, 2, 2, c, True, margin=.45); g.box(c, x, .30, .082, .078, .70, .712); g.cren(c, x, .30, .080, .076, .712, .010, .02, .008)
        for sx in (-1, 1):
            for sf in (-1, 1): g.lathe(c, x + sx * .072, .30 + sf * .068, [(.022, .40), (.020, .72), (.025, .724), (.001, .82)], 8, False)
    return [(-.46, .12, .15), (.46, .12, .15), (-.48, -.14, .14), (.48, -.14, .14), (-.44, .36, .12), (.44, .36, .12)]
HALLS = dict(fatih=fatih, kanuni=kanuni, yavuz=yavuz, barbaros=barbaros, selahaddin=selahaddin, cengiz=cengiz, timur=timur, iskender=iskender, sezar=sezar, hannibal=hannibal, napolyon=napolyon, jeanne=jeanne)
def hall(id):
    g = Geo(K); tr = HALLS[id](g) or []; g.build(); col = lib.T is THEMES['col']
    for i, (x, f, h) in enumerate(tr): (palm if col else pine if (i % 3 == 0 or lib.T['snow']) else oak)(x * K, -f * K, h * K * (1.25 if col else 1.1), 40 + i)

def castle(g, z=0, big=False, s=1.0):
    """z yükseltisi, s ölçek; bayrak burcunun tepesini verir"""
    g.dz = z; col = lib.T is THEMES['col']; st = 'sand' if col else 'stone'; roof = 'tile' if col else 'slate'
    def wl(x, f, p, d, h): g.box(st, x * s, f * s, p * s, d * s, -.12, h * s); g.cren(st, x * s, f * s, p * s, d * s, h * s, .026 * s, .030 * s, .010 * s)
    def tw(x, f, r, h, cone=False, n=10):
        g.lathe(st, x * s, f * s, [(r * 1.18 * s, -.12), (r * 1.08 * s, .04 * s), (r * s, h * s - .02 * s)], 32); g.rcren(st, x * s, f * s, r * s, h * s, n, .032 * s)
        if cone: g.cyl(st, x * s, f * s, r * .74 * s, h * s, (h + .05) * s); g.cyl(roof, x * s, f * s, r * .95 * s, (h + .05) * s, (h + .05 + r * 2.1) * s, .001); g.finial(x * s, f * s, (h + .04 + r * 2.1) * s, .05 * s)
        g.arch('glass', (x * s, f * s + r * s, 'f'), 0, h * s * .62, .009 * s, .045 * s, .004)
    wl(-.20, .27, .13, .022, .17); wl(.20, .27, .13, .022, .17); wl(0, -.27, .33, .022, .19); wl(-.33, 0, .022, .27, .17); wl(.33, 0, .022, .27, .17)
    tw(-.33, .27, .062, .26, big); tw(.33, .27, .062, .26); tw(-.33, -.27, .062, .30); tw(.33, -.27, .062, .32, True)
    g.box(st, 0, .28 * s, .085 * s, .045 * s, -.12, .24 * s); g.cren(st, 0, .28 * s, .085 * s, .045 * s, .24 * s, .024 * s, .028 * s, .010 * s); g.arch('cream', (0, .325 * s, 'f'), 0, 0, .042 * s, .15 * s, .003, True); g.arch('dark', (0, .325 * s, 'f'), 0, 0, .033 * s, .135 * s, .005, True)
    H = .50 if big else .42; g.box(st, -.04 * s, -.06 * s, .13 * s, .12 * s, -.05, H * s); g.cren(st, -.04 * s, -.06 * s, .13 * s, .12 * s, H * s, .028 * s, .034 * s, .012 * s); g.wins(-.04 * s, -.06 * s, .13 * s, .12 * s, (H - .16) * s, .055 * s, .011 * s, 3, 3); g.wins(-.04 * s, -.06 * s, .13 * s, .12 * s, (H - .28) * s, .045 * s, .009 * s, 2, 2)
    tw(.09, -.14, .055, H + .13, False, 9)
    g.gable(roof, st, .20 * s, .02 * s, .055 * s, .12 * s, -.05, .13 * s, .06 * s, 'y', .008 * s); g.gable(roof, st, -.23 * s, .08 * s, .05 * s, .09 * s, -.05, .11 * s, .05 * s, 'y', .008 * s); g.dz = 0
    return (.09 * s, -.14 * s, z + (H + .13) * s)
def alamut(g, z, s=1.0):
    col = lib.T is THEMES['col']; st = 'sand' if col else 'stone'; mast = castle(g, z, True, s); g.dz = z
    def tw(x, f, r, h, b=-.40): g.lathe(st, x * s, f * s, [(r * 1.3 * s, b), (r * 1.05 * s, 0), (r * s, h * s - .02)], 32); g.rcren(st, x * s, f * s, r * s, h * s, 10, .034 * s)
    tw(-.44, .02, .07, .36); tw(.45, .06, .065, .30); g.box(st, -.40 * s, .15 * s, .02 * s, .12 * s, -.3, .15 * s); g.box(st, -.17 * s, -.17 * s, .07 * s, .07 * s, 0, .66 * s); g.cren(st, -.17 * s, -.17 * s, .07 * s, .07 * s, .66 * s, .024 * s, .032 * s, .011 * s); g.wins(-.17 * s, -.17 * s, .07 * s, .07 * s, .55 * s, .05 * s, .010 * s, 2, 2)
    g.hip('tile' if col else 'slate', -.17 * s, -.17 * s, .05 * s, .05 * s, .66 * s, [(.02, .17 * s)], .0); g.finial(-.17 * s, -.17 * s, .82 * s, .07 * s); g.dz = 0; return mast
