"""Procedural Blender toolkit: every shot is a pure function of time; geometry is rebuilt per frame with velocities for true motion blur."""
import bpy, math, sys, os, time
import numpy as np
from mathutils import Vector, Matrix

BLUE = (0x00, 0x6D, 0xFD); INK = (0x0A, 0x14, 0x28)
def lin(c, a=1.0):
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return tuple(f(v / 255) for v in c) + (a,)

# ---------- easing ----------
clamp = lambda x, a=0., b=1.: np.minimum(np.maximum(x, a), b)
def ramp(t, a, b): return clamp((np.asarray(t, float) - a) / (b - a))
def smooth(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)
def out(x, p=3): return 1 - (1 - clamp(x)) ** p
def inn(x, p=3): return clamp(x) ** p
def inout(x, p=3): x = clamp(x); return np.where(x < .5, .5 * (2 * x) ** p, 1 - .5 * (2 - 2 * x) ** p)
def back(x, s=1.4): x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def spring(t, f=2.2, z=.5):
    t = np.maximum(t, 0); w = 2 * np.pi * f; wd = w * math.sqrt(1 - z * z)
    return 1 - np.exp(-z * w * t) * (np.cos(wd * t) + z / math.sqrt(1 - z * z) * np.sin(wd * t))
def mix(a, b, x): return a + (b - a) * x
def catmull(P, n):
    P = np.asarray(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    m = len(P) - 3; u = np.linspace(0, m, n); i = np.minimum(u.astype(int), m - 1); f = (u - i)[:, None]
    a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
def resample(P, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = np.linspace(0, s[-1], n); return np.stack([np.interp(q, s, P[:, k]) for k in range(3)], 1), s[-1]

# ---------- scene ----------
def reset(w=1920, h=1080, spp=32, fps=30, blur=.5):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles
    c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.adaptive_min_samples = 8
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    try: c.denoising_prefilter = 'FAST'
    except Exception: pass
    c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 2; c.transparent_max_bounces = 8
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.fps = fps
    sc.render.use_persistent_data = True
    sc.render.use_motion_blur = blur > 0; sc.render.motion_blur_shutter = max(blur, .01)
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.compression = 15
    return sc
def world(cam_color, ambient=.5, glossy=.12):
    """Camera sees a flat colour, diffuse light gets even ambient, reflections see a dim studio (keeps colours pure)."""
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; n = nt.nodes; n.clear()
    out_ = n.new('ShaderNodeOutputWorld'); lp = n.new('ShaderNodeLightPath'); A, B, C = (n.new('ShaderNodeBackground') for _ in range(3)); m1, m2 = n.new('ShaderNodeMixShader'), n.new('ShaderNodeMixShader')
    A.inputs[0].default_value = (1, 1, 1, 1); A.inputs[1].default_value = ambient; B.inputs[0].default_value = (.85, .93, 1, 1); B.inputs[1].default_value = glossy; C.inputs[0].default_value = lin(cam_color); C.inputs[1].default_value = 1
    L = nt.links.new; L(lp.outputs['Is Glossy Ray'], m1.inputs[0]); L(A.outputs[0], m1.inputs[1]); L(B.outputs[0], m1.inputs[2])
    L(lp.outputs['Is Camera Ray'], m2.inputs[0]); L(m1.outputs[0], m2.inputs[1]); L(C.outputs[0], m2.inputs[2]); L(m2.outputs[0], out_.inputs[0]); return C
def sun(rot=(.6, .3, 0), strength=2.4, angle=.12, color=(1, 1, 1)):
    d = bpy.data.lights.new('sun', 'SUN'); d.energy = strength; d.angle = angle; d.color = color
    o = bpy.data.objects.new('sun', d); o.rotation_euler = rot; bpy.context.collection.objects.link(o); return o
def area(loc, target, size=(2, 2), power=80, color=(1, 1, 1), spec=1.0):
    d = bpy.data.lights.new('area', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = size; d.energy = power; d.color = color
    o = bpy.data.objects.new('area', d); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(o); return o
def mat(name, color, rough=.5, metal=0., coat=0., spec=.5, sheen=0., sss=0., emit=0., image=None, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = lin(color) if max(color) > 1.01 else tuple(color) + (1,)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08; b.inputs['Specular IOR Level'].default_value = spec
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.05, .05, .05); b.inputs['Subsurface Scale'].default_value = .3
    if emit: b.inputs['Emission Color'].default_value = b.inputs['Base Color'].default_value; b.inputs['Emission Strength'].default_value = emit
    return m
class Dyn:
    """Mesh with fixed topology, positions updated every frame; carries a 'velocity' attribute for motion blur."""
    def __init__(s, name, verts, faces, mat=None, uv=None, smooth=True, mats=None, mat_idx=None):
        me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(verts).tolist(), [], (faces.tolist() if isinstance(faces, np.ndarray) else [list(f) for f in faces])); s.me = me
        s.ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(s.ob)
        for m in (mats or ([mat] if mat else [])): me.materials.append(m)
        if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        if mat_idx is not None: me.polygons.foreach_set('material_index', np.asarray(mat_idx, np.int32))
        if uv is not None:
            l = me.uv_layers.new(name='UVMap'); li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li)
            l.data.foreach_set('uv', np.asarray(uv, np.float32)[li].ravel())
        s.vel = me.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT'); me.update()
    def set(s, P, V=None):
        s.me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel())
        a = s.me.attributes.get('velocity')
        a.data.foreach_set('vector', (np.zeros(len(P) * 3, np.float32) if V is None else np.asarray(V, np.float32).ravel()))
        s.me.update()
    def anim(s, fn, t, fps=30, dt=1 / 120):
        a, b = fn(t - dt), fn(t + dt); s.set(fn(t), (b - a) / (2 * dt))
def grid_faces(nu, nv, closed_v=False, off=0):
    f = []
    for i in range(nu - 1):
        for j in range(nv if closed_v else nv - 1):
            j2 = (j + 1) % nv; f.append((off + i * nv + j, off + i * nv + j2, off + (i + 1) * nv + j2, off + (i + 1) * nv + j))
    return f
def frames_along(P):
    """Rotation-minimising frames."""
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    N = np.zeros_like(P); up = np.array([0, 0, 1.]) if abs(T[0, 2]) < .9 else np.array([1., 0, 0])
    N[0] = np.cross(T[0], up); N[0] /= np.linalg.norm(N[0])
    for i in range(1, len(P)):
        v = N[i - 1] - T[i] * (N[i - 1] @ T[i]); N[i] = v / (np.linalg.norm(v) + 1e-9)
    return T, N, np.cross(T, N)
def sweep(P, R, k=20, cap=True):
    """Tube vertices around polyline P with per-point radius R."""
    T, N, B = frames_along(P); a = np.linspace(0, 2 * np.pi, k, endpoint=False); R = np.broadcast_to(R, len(P))
    return (P[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * B[:, None])).reshape(-1, 3)
def lathe(profile, k=96):
    pr = np.asarray(profile, float); a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    V = np.stack([pr[:, 0, None] * np.cos(a), pr[:, 0, None] * np.sin(a), np.repeat(pr[:, 1, None], k, 1)], -1).reshape(-1, 3)
    return V, grid_faces(len(pr), k, True)
def plane(size, mat, z=0):
    s = size / 2; return Dyn('floor', [(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], [(0, 1, 2, 3)], mat, smooth=False)
def camera(lens=50, fstop=None):
    d = bpy.data.cameras.new('cam'); d.lens = lens; o = bpy.data.objects.new('cam', d); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop
    d.clip_start = .01; return o
def aim(cam, loc, target, roll=0., focus=None, lens=None):
    q = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y'); cam.matrix_world = Matrix.Translation(Vector(loc)) @ q.to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, 'Z')
    if focus is not None: cam.data.dof.focus_distance = focus if np.isscalar(focus) else (Vector(focus) - Vector(loc)).length
    if lens: cam.data.lens = lens
def bake_camera(cam, fn, f0, f1, fps=30):
    """Key the camera so Cycles can blur its movement."""
    for f in range(f0 - 1, f1 + 2):
        fn(f / fps); 
        for p in ('location', 'rotation_quaternion'): 
            cam.rotation_mode = 'QUATERNION'; cam.keyframe_insert(p, frame=f)
        if cam.data.dof.use_dof: cam.data.dof.keyframe_insert('focus_distance', frame=f)
        cam.data.keyframe_insert('lens', frame=f)

def link_only(lights, objs):
    """Softboxes that only the steel can see: rich reflections without washing out the rest."""
    c = bpy.data.collections.new('steel'); [c.objects.link(o) for o in objs]
    for l in lights: l.light_linking.receiver_collection = c
