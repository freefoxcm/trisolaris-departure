"""Short exposures of fixed 3D grains and nozzle lights in the moving camera."""

import numpy as np
from voyage34.flight import cam, smooth

vert = """#version 330
in vec4 ends;
in vec4 ink;
in float depth;
uniform float nearplane;
out vec2 uvStroke,screen;
flat out vec3 radiance;
void main(){
 vec2 L=(ends.zw-ends.xy)*vec2(1280.,720.);
 vec2 crossL=normalize(vec2(-L.y,L.x));
 float u=float(gl_VertexID/2);
 float v=float(gl_VertexID%2)*2.-1.;
 vec2 p=mix(ends.xy,ends.zw,u)+v*ink.a*crossL/vec2(1280.,720.);
 uvStroke=vec2(u,v);screen=p;
 radiance=ink.rgb;
 p.x=.5+(p.x-.5)*.7441860465;gl_Position=vec4(p*2.-1.,1.-2.*nearplane/depth,1.);
}"""
frag = """#version 330
in vec2 uvStroke,screen;
uniform float approach,periphery;
flat in vec3 radiance;
out vec4 color;
void main(){
 float u=uvStroke.x, v=uvStroke.y;
 float a=smoothstep(0.,.82,u)*(1.-smoothstep(.89,1.,u));
 // Fade only the part of a streak crossing the expanding formation.
 vec2 delta=(screen-vec2(.51,.50))*vec2(1.,1.18);
 float clear=1.-smoothstep(.14,.51,length(delta));
 a*=1.-.83*approach*clear;
 if(periphery>0.5){
   vec2 pos=abs(screen-.5)*2.;
   float rim=smoothstep(.67,.93,max(pos.x,pos.y));
   // Leave the lateral wing tips and the subtitle baseline clear.
   float wing=smoothstep(.71,.94,pos.x)*(1.-smoothstep(.04,.39,pos.y));
   float textSafe=(1.-smoothstep(.21,.43,pos.x))*(1.-smoothstep(.07,.19,screen.y));
   a*=rim*(1.-.66*wing)*(1.-textSafe);
 }
 float off=v/(.45+.55*u);
 color=vec4(radiance*a*(exp(-off*off*15.)+.095*exp(-off*off*2.9)),0.);
}"""


class OriginalExposure:
    def __init__(self, ctx, gl):
        self.gl = gl
        self.program = ctx.program(vertex_shader=vert, fragment_shader=frag)
        self.buf = ctx.buffer(reserve=64000 * 36, dynamic=True)
        self.mesh = ctx.vertex_array(self.program, [(self.buf, "4f 4f 1f/i", "ends", "ink", "depth")])
        rng = np.random.default_rng(693)
        m = 7600
        closest = rng.uniform(165.5, 185.95, m)
        samples = np.arange(165, 186.6, 0.02)
        route = np.stack([cam(t)[0] for t in samples])
        vel = np.gradient(route, axis=0) / 0.02
        nearest = np.rint((closest - 165.0) / 0.02).astype(int)
        v = vel[nearest]
        speed = np.linalg.norm(v, axis=1)
        side = np.stack([v[:, 1], -v[:, 0], np.zeros(m)], 1)
        side /= np.linalg.norm(side, axis=1)[:, None]
        up = np.cross(side, v) / speed[:, None]
        theta = rng.uniform(0, 2 * np.pi, m)
        dist = rng.uniform(0.044, 0.21, m) * np.maximum(speed, 870.0)
        self.xyz = (
            route[nearest]
            + (side * np.cos(theta[:, None]) + up * np.sin(theta[:, None])) * dist[:, None]
        )
        self.when = closest
        self.size = rng.uniform(1.55, 3.9, m)
        self.power = 0.026 + 0.47 * rng.random(m) ** 3
        self.tint = np.stack([rng.uniform(0.28, 0.62, m), rng.uniform(0.59, 0.85, m), np.ones(m)], 1)
        self.reach = rng.uniform(0.48, 1.32, m)
        self.power *= rng.uniform(0.62, 1.24, m)
        self.size *= rng.uniform(0.65, 1.15, m)

    def draw(self, t, eye, w, l, near, points):
        env = smooth(151.6, 153.25, 0.9 * t) * (1.0 - smooth(182.55, 185.35, t))
        if env <= 0:
            return
        blast = 1.0 - smooth(168.15, 170.3, t)
        select = (self.when > t - 0.12) & (self.when < t + 0.83)
        xyz = self.xyz[select]
        n = len(xyz)
        ne = points[(np.linalg.norm(points - eye, axis=1) < 3100.0)]
        world = np.concatenate((xyz, ne))
        p = (world - eye) @ w.T
        old, prev, l0 = cam(t - 0.054 - 0.043 * blast)
        q = (world - old) @ prev.T
        uv = 0.5 + (p[:, :2] * [l, l * 16 / 9]) / p[:, 2:].clip(2)
        src = 0.5 + (q[:, :2] * [l0, l0 * 16 / 9]) / q[:, 2:].clip(2)
        src[:n] = uv[:n] + (src[:n] - uv[:n]) * self.reach[select, None]
        lengths = np.linalg.norm((uv - src) * [1280, 720], axis=1)
        edge = np.maximum(abs(uv[:, 0] - 0.5), abs(uv[:, 1] - 0.5)) * 2
        bright = (
            env
            * smooth(0.41, 0.95, edge)
            * (1.0 - smooth(1.10, 1.48, edge))
            * smooth(6.0, 45.0, lengths)
        )
        bright *= smooth(6.0, 42.0, p[:, 2]) * (q[:, 2] > 3.0)
        bright[:n] *= self.power[select] * (1.64 + 0.67 * blast)
        bright[n:] *= 0.47 * (1.0 - blast)
        size = np.r_[self.size[select], np.full(len(ne), 4.3)]
        tint = np.vstack([self.tint[select], np.tile([0.22, 0.57, 1.0], (len(ne), 1))])
        src = uv + (src - uv) * np.minimum(1.0, (170.0 + 150.0 * blast) / lengths.clip(1))[:, None]
        render = bright > 0.001
        if not render.any():
            return
        data = np.column_stack([src, uv, tint * bright[:, None], size, p[:, 2]])[render].astype("f")
        self.program["nearplane"] = near
        self.buf.write(data.tobytes())
        self.mesh.render(self.gl.TRIANGLE_STRIP, vertices=4, instances=len(data))


class Approach(OriginalExposure):
    def __init__(self, ctx, gl):
        super().__init__(ctx, gl)
        rng = np.random.default_rng(8317)
        # Fixed dust positions in a forward-moving coordinate system.
        count = 10900
        self.z = rng.uniform(-0.2, 13.2, count)
        r = rng.uniform(0.045, 0.245, count)
        a = rng.uniform(0, 2 * np.pi, count)
        self.xy = np.stack([r * np.cos(a), r * np.sin(a)], 1)
        self.gain = 0.055 + 0.62 * rng.random(count) ** 2.3
        self.span = rng.uniform(0.53, 1.44, count)
        self.width = rng.uniform(1.45, 3.85, count)
        # Use a fixed subset throughout each streak lifetime to avoid flicker.
        self.gain *= rng.random(count) > 0.24
        self.power *= np.where(self.when < 169.6, rng.random(len(self.when)) > 0.22, True)

    def draw(self, t, eye, w, l, near, points):
        approach = smooth(163.1, 166.6, t) * (1.0 - smooth(168.35, 170.4, t))
        self.program["approach"] = float(approach)
        if 0.9 * t > 151.6:
            super().draw(t, eye, w, l, near, points)
        # Screen time: the outer dust dies away before the formation fills the frame.
        fadeout = smooth(147.2, 150.3, 0.9 * t)
        env = smooth(160.085, 160.75, t) * (1.0 - fadeout) ** 1.35
        if env < 0.0001:
            return
        u = t - 160.1
        advance = 0.71 * u + 0.069 * u * u
        dt = self.z - advance
        sel = (dt > 0.026) & (dt < 0.86)
        z = dt[sel]
        exposure = (0.095 + 0.0165 * u) * self.span[sel]
        exposure *= (1.0 - 0.12 * approach) * (1.0 - 0.32 * fadeout)
        ray = self.xy[sel] * [l, l * 16 / 9]
        turn = smooth(165.85, 167.25, t) * (1.0 - smooth(167.25, 168.65, t))
        center = np.array([0.5 - 0.049 * turn, 0.506 + 0.012 * turn])
        uv = center + ray / z[:, None]
        src = center + ray / (z + exposure)[:, None]
        rho = np.linalg.norm((uv - 0.5) * [1.0, 0.62], axis=1)
        fade = smooth(0.035, 0.09, z) * (1.0 - smooth(0.65, 0.86, z))
        power = (
            env
            * fade
            * self.gain[sel]
            * (1.1 + 0.115 * u)
            * smooth(0.17, 0.41, rho)
            * (1.0 - smooth(0.61, 0.98, rho))
        )
        data = np.column_stack(
            [src, uv, power[:, None] * [0.31, 0.64, 1.0], self.width[sel], z * 12000.0]
        )
        data = data[power > 0.0006].astype("f")
        if not len(data):
            return
        self.program["nearplane"] = near
        self.buf.write(data.tobytes())
        self.mesh.render(self.gl.TRIANGLE_STRIP, vertices=4, instances=len(data))


class Exposure(Approach):
    def __init__(self, ctx, gl):
        super().__init__(ctx, gl)
        # Jittered crossings distribute the grains across successive shutter intervals.
        rng = np.random.default_rng(2151)
        count = 810
        i = np.arange(count)
        self.cross = 147.8 + (i + rng.random(count)) / 140.0
        theta = i * 2.39996323 + rng.uniform(-0.48, 0.48, count)
        direction = np.column_stack([np.cos(theta), np.sin(theta) * 16 / 9])
        self.out = 0.5 * direction / np.max(np.abs(direction), axis=1)[:, None]
        self.depth = rng.uniform(0.31, 0.59, count)
        self.shutter = rng.uniform(0.051, 0.118, count)
        self.tintEdge = rng.uniform(0.14, 0.55, count)[:, None] * [0.35, 0.69, 1.0]
        self.halfWidth = rng.uniform(1.6, 3.45, count)

    def draw(self, t, eye, w, l, near, points):
        self.program["periphery"] = 0.0
        super().draw(t, eye, w, l, near, points)
        s = 0.9 * t
        mix = smooth(147.75, 149.7, s) * (1.0 - smooth(151.72, 153.05, s))
        if mix <= 0.0:
            return
        sel = (self.cross > s - 0.23) & (self.cross < s + 0.60)

        def travel(sec):
            u = sec - 148.0
            return 0.66 * u + 0.042 * u * u

        z = self.depth[sel] + travel(self.cross[sel]) - travel(s)
        turn = smooth(165.85, 167.25, t) * (1.0 - smooth(167.25, 168.65, t))
        center = np.array([0.5 - 0.049 * turn, 0.506 + 0.012 * turn])
        ray = (0.5 + self.out[sel] - center) * self.depth[sel, None]
        uv = center + ray / z[:, None].clip(0.035)
        src = center + ray / (z + travel(s) - travel(s - self.shutter[sel]))[:, None].clip(0.035)
        data = np.column_stack([src, uv, mix * self.tintEdge[sel], self.halfWidth[sel], z * 21000.0])
        data = data[z > 0.085].astype("f")
        if not len(data):
            return
        self.program["periphery"] = 1.0
        self.program["nearplane"] = near
        self.buf.write(data.tobytes())
        self.mesh.render(self.gl.TRIANGLE_STRIP, vertices=4, instances=len(data))
