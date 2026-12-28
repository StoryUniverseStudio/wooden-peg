"""Builds the Wooden peg node group: a whittled peg with a notch. Imported by the other scripts."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi = g, 0, None; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = v
        else: self.L(v, s)
    def m(self, op, *a):
        n = self.N('ShaderNodeMath', operation=op)
        for i, v in enumerate(a): self.put(v, n.inputs[i])
        return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        n = self.N('ShaderNodeCombineXYZ'); [self.put(v, n.inputs[i]) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def sep(self, v): n = self.N('ShaderNodeSeparateXYZ'); self.L(v, n.inputs[0]); return n.outputs[:3]
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])


def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def build():
    g, I, S = group('Wooden peg')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .30, .03, 3, 'DISTANCE'); S(p, 'Thickness', 'Float', .028, .005, .4, 'DISTANCE'); S(p, 'Above ground', 'Float', .10, 0, 3, 'DISTANCE', 'How much is above the origin'); S(p, 'Point', 'Float', .4, 0, 1, 'FACTOR', 'How much of the length is sharpened')
    p = I.new_panel('Shape'); S(p, 'Notch', 'Float', .42, 0, .7, 'FACTOR', 'How deep the notch is. It faces +X'); S(p, 'Notch height', 'Float', .035, .005, 1, 'DISTANCE', 'Down from the top'); S(p, 'Knife marks', 'Float', .7, 0, 1, 'FACTOR', '0 is a smooth, round stick'); S(p, 'Bend', 'Float', .3, 0, 1, 'FACTOR'); S(p, 'Hammered', 'Float', .4, 0, 1, 'FACTOR', 'How battered the top is'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different peg for each number')
    p = I.new_panel('Materials'); S(p, 'Wood', 'Material'); S(p, 'End grain', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, cl, pick, ease, noise = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.pick, q.ease, q.noise
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); H, R = gi['Length'], mul(gi['Thickness'], .5); pos = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); hero = q.lt(lvl, .5)
    cu = q.N('GeometryNodeMeshCube'); cu.inputs[0].default_value = (2., 2., 1.); [q.L(pick(lvl, 41., 7., 3.), cu.inputs[i]) for i in (1, 2)]; q.L(pick(lvl, mn(m('ROUND', mul(H, 900.)), 700.), 40., 9.), cu.inputs[3])
    ln = mx(m('SQRT', add(mul(pos[0], pos[0]), mul(pos[1], pos[1]))), 1e-6); k = div(mx(q.ab(pos[0]), q.ab(pos[1])), ln); geo, C = q.keep(cu.outputs[0], dict(u=mul(pos[0], k), v=mul(pos[1], k), h=add(pos[2], .5), top=q.gt(pos[2], .4999), out=q.gt(mx(q.ab(pos[0]), q.ab(pos[1])), .999)))
    u, v, h = C['u'], C['v'], C['h']; down = sub(1., h); z = mul(down, H); r = m('SQRT', add(mul(u, u), mul(v, v))); an = m('ARCTAN2', v, u); ca, sa = div(u, mx(r, 1e-5)), div(v, mx(r, 1e-5))
    # flat cuts, each a slice taken off the round
    mark = gi['Knife marks']; body = add(1., mul(noise((ca, sa, div(z, gi['Thickness'])), (.9, .9, .35), 2., 3.), .07)); tip = q.ease(h, 0., mx(gi['Point'], .001)); taper = add(.07, mul(.93, q.pw(tip, .72))); rad = mul(body, taper)
    for i in range(9):
        a = add(mul(6.2832 / 9 * i, 1.), mul(q.rnd(30 + i, -.35, .35), 1.)); lean = noise((div(z, mul(gi['Thickness'], 2.6)), float(i * 3.7), 0.), 1., 1., 9. + i); flat = mul(taper, add(q.rnd(50 + i, .86, .97), mul(lean, .06))); c = m('COSINE', sub(an, a)); lim = div(flat, mx(c, .05)); rad = q.sw(mul(mark, q.gt(c, .3)), rad, mn(rad, lim))
    batter = mul(gi['Hammered'], sub(1., ease(z, 0., mul(gi['Thickness'], .55)))); rad = mul(rad, add(1., mul(batter, add(.14, mul(noise((ca, sa, 0.), 3.4, 3., 25.), .13))))); x, y = mul(rad, r, ca), mul(rad, r, sa)
    # the notch: a square shoulder above, a slope below
    d = sub(z, gi['Notch height']); T = gi['Thickness']; deep = mul(gi['Notch'], 2., mul(ease(d, mul(T, -.05), mul(T, .07)), sub(1., cl(div(d, mul(T, 1.05)))))); x = mn(x, sub(add(1., mul(q.lt(deep, .001), 9.)), deep))
    fuzz = mul(hero, add(mul(noise((mul(x, 1.), y, div(z, T)), (9., 9., 1.6), 4., 33.), .010), mul(C['top'], noise((x, y, 0.), 4.2, 4., 37.), .02))); x, y = mul(x, add(1., fuzz)), mul(y, add(1., fuzz)); lift = mul(C['top'], add(mul(noise((x, y, 0.), 1.6, 3., 39.), .10), mul(gi['Hammered'], q.pw(r, 3.), -.16)), R); bow = mul(gi['Bend'], T, .55, m('SINE', mul(h, 3.14159)))
    geo = q.move(geo, q.xyz(add(mul(x, R), mul(bow, .5)), add(mul(y, R), bow), add(sub(gi['Above ground'], z), lift))); here = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); end = q.gt(q.on_face(C['top']), .99) if False else q.on_face(C['top'])
    isend = q.gt(end, .999); geo, E = q.keep(geo, dict(e=isend), 'FACE'); sel = E['e']; uvx = q.sw(sel, here[2], add(here[0], .225)); uvy = q.sw(sel, mul(q.ab(an), R), add(here[1], .225)); geo = q.store(geo, 'UVMap', q.xyz(uvx, uvy, 0.), 'FLOAT2', 'CORNER')
    low = ease(mul(here[2], -1.), -.03, .0); vals = dict(grime=cl(add(mul(low, .55), mul(ease(noise((here[0], here[1], here[2]), 40., 4., 43.), .1, .7), .35))), wear=mul(batter, .25), cavity=mul(ease(deep, .25, .6), .35))
    for name, w in vals.items(): geo = q.store(geo, name, w)
    geo = q.paint(q.paint(geo, 'Wood'), 'End grain', sel); q.finish(geo, q.gt(H, 0.), .75); menu.default_value = 'Hero'; return g
