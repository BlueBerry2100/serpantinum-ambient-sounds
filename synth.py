"""Generate four stereo sound effects using periodic filtered noise, no recordings."""
from pathlib import Path
import hashlib
import json
import subprocess
import numpy as np

RATE = 48000
SECONDS = 60
N = RATE * SECONDS
rng = np.random.default_rng(20261230)
freq = np.fft.rfftfreq(N, 1/RATE)
time = np.arange(N) / SECONDS


def band(low, high):
    envelope = (freq/low)**2 / (1 + (freq/low)**2) / (1 + (freq/high)**4)
    signal = np.fft.irfft(np.fft.rfft(rng.standard_normal(N)) * envelope)
    return signal / signal.std()


def swell(cycles, phase=0):
    return (1 + np.sin(time * cycles * 2*np.pi + phase)) / 2


def render(kind, side):
    if kind == "Soft rain":
        bed = .76*band(120, 1100) + .38*band(900, 6900)
        for start in rng.integers(0, N, 14000):
            size = rng.integers(120, 1600)
            i = np.arange(size)
            drop = np.sin(i * rng.uniform(.12, .68)) + rng.normal(0, .45, size)
            bed[(start+i) % N] += drop * np.exp(-5*i/size) * np.minimum(1, i/28) * rng.uniform(.4, 3)
        return bed * (.8 + .17*swell(3) + .06*swell(11))
    if kind == "Slow surf":
        wave = swell(7, .23*side + .75*np.sin(4*np.pi*time))**2
        foam = swell(7, -.9 + .55*np.sin(4*np.pi*time))**3
        return (.45 + wave)*band(50,280) + (.18 + .6*wave)*band(250,1100) + (.07 + foam*.38)*band(900,5100)
    if kind == "Wind in reeds":
        gust = swell(5, .15*side) * (.6+.4*swell(14))
        return (.55+gust)*band(90,420) + (.2+gust)*band(500,1800) + (.18+.36*gust*swell(33,side))*band(1600,5200)
    return (.48+.6*swell(4)+.27*swell(9, .3*side))*band(38,155) + (.2+.25*swell(6))*band(160,520)


def build():
    out = Path("dist")
    out.mkdir(exist_ok=True)
    sounds = []
    for group, name in [("Water","Soft rain"), ("Water","Slow surf"),
                        ("Wind","Wind in reeds"), ("Wind","Valley breeze")]:
        slug = name.lower().replace(" ", "-")
        stereo = np.column_stack([render(name,0), render(name,1)])
        stereo = .85*stereo + .15*stereo[:,::-1]
        path = out / (slug+".opus")
        pcm = np.tanh(stereo * (.115 / stereo.std())).astype("<f4")
        subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(RATE),
                        "-ac","2","-i","pipe:0","-c:a","libopus","-b:a","144k",str(path)],
                       input=pcm.tobytes(),check=True)
        sounds.append(dict(id=slug, group=group, title=name, size=path.stat().st_size,
                           sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                           author="BlueBerry2100", license="CC0-1.0"))
    Path("catalog.json").write_text(json.dumps(dict(schema=1,release="v1.0.0",sounds=sounds),indent=2)+"\n")


if __name__ == "__main__":
    build()
