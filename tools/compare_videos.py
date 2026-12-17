# Compares two finished videos: picture (how alike every half second is) and sound (loudness over time, by measurement).
# usage: python tools/compare_videos.py <one.mp4> <other.mp4>
import sys, os, subprocess
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine"))
import sound

def small(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "fps=2,scale=108:192:in_color_matrix=bt709,format=rgb24", "-f", "rawvideo", "pipe:"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, 192, 108, 3).astype(float)
def main(a, b):
    p, q = small(a), small(b); n = min(len(p), len(q)); d = np.abs(p[:n] - q[:n]).mean(axis=(1, 2, 3)); worst = np.argsort(-d)[:8]
    print(f"picture: {len(p)} and {len(q)} samples; average difference {d.mean():.1f} of 255; largest: " + ", ".join(f"{d[i]:.0f} at {i / 2:.1f} s" for i in worst))
    x, y = sound.read(a), sound.read(b); print(f"length of the sound {len(x) / sound.SR:.2f} and {len(y) / sound.SR:.2f} s; loudness {sound.lufs(x):.1f} and {sound.lufs(y):.1f} LUFS; loudest point {sound.db(np.abs(x).max()):.1f} and {sound.db(np.abs(y).max()):.1f} dB")
    n = min(len(x), len(y)); hop = sound.SR // 2; ex, ey = (np.array([sound.db(sound.rms(v[i:i + hop])) for i in range(0, n - hop, hop)]) for v in (x, y)); e = ey - ex; worst = np.argsort(-np.abs(e))[:10]
    print(f"half-second levels: middle difference {np.median(e):+.1f} dB, nine in ten within {np.percentile(np.abs(e - np.median(e)), 90):.1f} dB; largest: " + ", ".join(f"{e[i]:+.1f} at {i / 2:.1f} s" for i in worst))
    k = int(20 * sound.SR); u, v = x[:k].mean(axis=1), y[:k].mean(axis=1); f = np.fft.irfft(np.fft.rfft(v, 2 * k) * np.conj(np.fft.rfft(u, 2 * k))); s = int(np.argmax(f)); print(f"the second one's sound is {(s if s < k else s - 2 * k) / sound.SR * 1000:+.1f} ms later")
if __name__ == "__main__": main(*sys.argv[1:3])
