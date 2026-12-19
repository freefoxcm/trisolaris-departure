from pathlib import Path
import sys, subprocess as sp
import numpy as np

root = Path(__file__).resolve().parents[1]
out = root / "work/audio"
out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(root / "Voyage180"))
from voyage44 import rail


def track(s):
    t = rail.scene(s) / 0.9 if s < 108 else s / 0.9
    eye, view, focal = rail.camera(s) if s < 108 else rail.base.cam(t)
    xyz = rail.dynamics(t)[0]
    if s < 60:
        xyz = rail.place(s, xyz)
    elif s < 70:
        xyz = rail.arc.place(s, xyz)
    elif s < 108:
        xyz = rail.base.place(s, xyz)
    local = (xyz - eye) @ view.T
    distance = np.linalg.norm(local, axis=2)
    index = distance.argmin(axis=0)
    return np.array([distance.min(axis=0), local[index, np.arange(25), 0], index])


def trajectories():
    times = np.arange(3600) / 20
    data = np.array([track(s) for s in times])
    np.save(out / "audio-path.npy", data)


if __name__ == "__main__" and "--track" in sys.argv:
    trajectories()
rate = 48000
ff = ["ffmpeg", "-v", "error", "-nostdin", "-y"]
rng = np.random.default_rng(551)
fx = np.zeros((180 * rate, 2), "f")


def read(path, channels=2):
    data = sp.check_output(ff + ["-i", path, "-ac", str(channels), "-ar", "48000", "-f", "f32le", "-"])
    return np.frombuffer(data, "<f4").reshape(-1, channels)


def noise(n, low, high):
    size = 1 << (n - 1).bit_length()
    f = np.fft.rfftfreq(size, 1 / rate)
    band = np.minimum((f / low) ** 3, 1) / np.sqrt(1 + (f / high) ** 8)
    y = np.fft.irfft(np.fft.rfft(rng.standard_normal(size)) * band)[:n]
    return y / y.std()


def motor(start, envelope, pitch, level, pan):
    first = round(start * rate)
    n = round(envelope[-1][0] * rate)
    t = np.arange(n) / rate
    gain = level * np.interp(t, *zip(*envelope))
    hz = np.interp(t, *zip(*pitch))
    phase = 2 * np.pi * np.cumsum(hz * (1 + 0.009 * noise(n, 2, 8))) / rate
    tone = np.sin(phase) + 0.48 * np.sin(2.01 * phase) + 0.29 * np.sin(3.02 * phase)
    core = 0.45 * tone + 0.68 * noise(n, 39, 118)
    exhaust = 0.52 * noise(n, 120, 430) + 0.19 * noise(n, 440, 1800)
    exhaust *= 0.45 + 0.75 * (gain / level)
    position = np.interp(t, *zip(*pan)).clip(-0.94, 0.94)
    for channel, side in enumerate([-1, 1]):
        texture = exhaust + 0.23 * noise(n, 96, 950)
        y = gain * (core * np.sqrt(1 + side * 0.39 * position) + texture * np.sqrt(1 + side * position))
        fx[first : first + n, channel] += y
        for delay, amp in [
            (741 + channel * 290, 0.16),
            (2610 - channel * 418, 0.095),
            (4931 + channel * 777, 0.06),
        ]:
            fx[first + delay : first + n + delay, 1 - channel] += amp * y


def passes(data):
    distance, lateral, groups = data.transpose(1, 0, 2)
    closest = (distance < np.roll(distance, 1, 0)) & (distance < np.roll(distance, -1, 0))
    for k, i in zip(*np.where(closest & (distance < 900))):
        s = k / 20
        if not 2 < s < 70:
            continue
        d = distance[k, i]
        speed = np.sqrt(max(0, distance[k - 5, i] ** 2 - d * d)) * 4
        width = np.clip(510 / max(speed, 1), 0.48, 1.65)
        if i == 0:
            width = 1.75
        pan = [(width + j / 20, 1.45 * lateral[k + j, i] / distance[k + j, i]) for j in range(-35, 36)]
        strength = 0.064 * min(1, (230 / d) ** 0.83)
        if i == 0:
            strength = 0.046
        freq = 45 if i == 0 else 62 + i % 6 * 4
        motor(
            s - width,
            [(0, 0), (0.6 * width, 0.28), (width, 1), (1.34 * width, 0.61), (2.65 * width, 0)],
            [
                (0, 1.26 * freq),
                (0.86 * width, 1.16 * freq),
                (1.18 * width, 0.79 * freq),
                (2.65 * width, 0.64 * freq),
            ],
            strength,
            pan,
        )


def smoothstep(x):
    u = np.clip(x, 0, 1)
    return u * u * (3 - 2 * u)


def fleet_thrust(t, ignition):
    # Accumulate exhaust across each side of the frame as more engines light.
    starts = 0.9 * (135 - rail.dynamics(135)[1][:, 0])
    grid = np.arange(0, t[-1] + 0.02, 0.02)
    field = np.zeros((2, len(grid)))
    for s in np.arange(ignition, 134.1, 0.25):
        active = (starts >= s - 0.001) & (starts < s + 0.249)
        if not active.any():
            continue
        eye, view, _ = rail.base.cam(s / 0.9)
        relative = rail.dynamics(s / 0.9)[0][active, 0] - eye
        distance = np.linalg.norm(relative, axis=1)
        pan = np.clip(3 * (relative @ view[0]) / distance, -0.9, 0.9)
        weight = 1 / (1 + distance / 15000)
        stereo = np.array([1 - pan, 1 + pan]) @ weight
        age = grid - (s - ignition)
        plume = smoothstep(age / 0.85) * np.exp(-np.maximum(age, 0) / 4.5)
        field += stereo[:, None] * plume
    return [np.interp(t, grid, side / field.max()) for side in field]


def rocket():
    ignition = 120.24
    first = round(ignition * rate)
    n = 23 * rate
    t = np.arange(n) / rate
    field = fleet_thrust(t, ignition)
    # The initial pressure front grows into continuous full thrust. Keep the
    # deepest octave centered and let the turbulent plume spread out behind it.
    front = smoothstep(t / 0.115) * np.exp(-t / 1.08)
    swell = smoothstep(t / 0.38) * (1 - smoothstep((t - 13) / 8))
    rolling = 1 + 0.15 * np.tanh(noise(n, 0.45, 2.9)) + 0.10 * np.tanh(noise(n, 4, 13))
    pressure = 0.79 * noise(n, 29, 75) + 0.61 * noise(n, 72, 160)
    body = noise(n, 145, 430)
    jet = noise(n, 350, 1150)
    # Uneven turbulent wave fronts give the exhaust a tearing edge.
    flow = noise(n, 65, 310)
    samples = np.arange(n)
    shock = np.interp(samples + 29 * flow, samples, flow)
    shock -= shock.mean()
    shock /= shock.std()
    for channel in range(2):
        load = swell * (0.94 + 0.38 * field[channel])
        roughness = 1 + 0.34 * np.tanh(noise(n, 3, 26)) + 0.17 * np.tanh(noise(n, 30, 85))
        mid = 0.42 * body + 0.26 * noise(n, 125, 510) + 0.27 * shock
        spray = 0.19 * jet + 0.16 * noise(n, 490, 1780) + 0.091 * noise(n, 1500, 4500)
        bass = (0.112 * load + 0.133 * front) * pressure * rolling
        plume = (0.109 * load + 0.042 * front) * (mid * rolling + spray * roughness)
        fx[first : first + n, channel] += bass + plume


def launch():
    motor(
        108.35,
        [(0, 0), (8, 0.63), (11, 1), (11.72, 0)],
        [(0, 35), (9, 68), (11.72, 103)],
        0.029,
        [(0, 0)],
    )
    rocket()


def write(name, x):
    sp.run(
        ff + ["-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", out / name],
        input=x.astype("<f4").tobytes(),
        check=True,
    )


def mix():
    # Optional stems must match the picture length. Missing layers are silent.
    def stem(path, channels=2):
        if not path.exists():
            print("Silent stem:", path.name)
            return np.zeros((len(fx), channels), "f")
        audio = read(path, channels)
        if len(audio) != len(fx):
            raise ValueError(f"{path} must be 180 seconds")
        return audio

    voice = stem(out / "voice.wav", 1)
    music = stem(root / "local/music.wav")
    times = np.arange(len(fx)) / rate
    bed = stem(root / "local/ambience.wav")
    ambience = np.interp(
        times, [0, 1, 3, 43, 49, 100, 108, 120], [1, 1, 0.18, 0.18, 0.88, 0.88, 0.55, 0]
    )
    fx[:] += bed * ambience[:, None]
    fx[:] = 0.74 * np.tanh(fx / 0.74)
    # Bring back the approved chase stem after the last ignition has decayed.
    chase = stem(root / "local/chase.wav")
    tail = slice(136 * rate, None)
    fx[tail] += chase[tail] * smoothstep((times[tail] - 136) / 4)[:, None]
    duck = np.interp(
        times,
        [0, 108, 117, 120.18, 121.7, 125, 134, 141, 144, 150, 165, 167, 180],
        [0, 0, 2, 9, 8, 5, 5, 2, 3, 6, 6, 0, 0],
    )
    power = np.sqrt((fx.reshape(-1, 960, 2) ** 2).mean((1, 2)))
    mask = np.clip((power - 0.019) * 85, 0, 5)
    window = np.hanning(45)
    ride = np.convolve(mask, window / window.sum(), "same")
    duck = np.maximum(duck, np.interp(times, np.arange(len(ride)) * 0.02, ride))
    score = music * 10 ** (-duck[:, None] / 20)
    final = voice + score + fx
    for a, b in [(12, 20), (120, 134), (144, 152), (152, 166)]:
        print(
            a,
            [
                round(float(10 * np.log10(max(1e-12, np.mean(x[a * rate : b * rate] ** 2)))), 2)
                for x in (fx, score)
            ],
        )
    print("peak", abs(final).max())
    write("B55-Rocket-Engines.wav", fx)
    write("B55-Rocket-Mix.wav", final * min(1, 0.84 / abs(final).max()))
    sp.run(
        ff
        + ["-i", out / "B55-Rocket-Mix.wav", "-c:a", "aac", "-b:a", "320k", out / "B55-Rocket-Mix.m4a"],
        check=True,
    )


if __name__ == "__main__" and "--track" not in sys.argv:
    trajectories()
    passes(np.load(out / "audio-path.npy"))
    launch()
    mix()
