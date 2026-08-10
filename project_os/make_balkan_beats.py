#!/usr/bin/env python3
"""
make_balkan_beats.py — Generiše 10 ORIGINALNYH Balkan-inspirisanih beatova
koristeći isključivo sintisajzator (numpy oscilatori) — nema sample, nema AI,
nema YouTube izvora. Svaki beat je jedinstveni po BPM/u/stepu/melodiji.

Tipovi (10 figli):
 1  sevdalinka   78 BPM  A minor  3/4 valjak, melodični
 2  turbo_folk   126 BPM  F major  4/4, bouncy hi-hats
 3  balkan_brass 104 BPM  D minor  7/8 martenjaci, parni horneti
 4  cocek         142 BPM  G minor  2/4 orkestar akcija
 5  kolo         112 BPM  E minor  7/8 kolo igra
 6  ohrid        118 BPM  C major  4/4 folk flow
 7  balkan_trap  138 BPM  Bb minor  trap hi-hats + sevdah melody
 8  novi_val     128 BPM  A major  4/4 sintisajzatori 80-e
 9  orthodox     90  BPM  D minor  4/4, istočni modus
10 modern_exyu 120 BPM  F# minor  4/4, trap-influenced
Generiše WAV -> konvertuje u MP3 (192kbps CBR) u shop/beats/.
Upotreba: python make_balkan_beats.py              # generiše sve 10
           python make_balkan_beats.py --list      # pokaži konfig
"""
import sys, os, subprocess, datetime, json
HERE = os.path.dirname(os.path.abspath(__file__))
SHOP_BEATS = os.path.join(HERE, "..", "shop", "beats")
os.makedirs(SHOP_BEATS, exist_ok=True)

SR = 44100
def s(t): return int(SR*t)

# --- oscilatori / efekti (izvozjeni iz make_trap_beat) ---
def adsr(n, a=0.005, d=0.05, s_level=0.7, r=0.12):
    na, nd, nr = s(a), s(d), s(r)
    if s_level > 1: s_level = 1
    slen = max(0, n - na - nd - nr)
    # ako release prelazi granice, skraći ga
    if na + nd + slen + nr > n:
        nr = max(0, n - na - nd - slen)
    env = np.ones(n)
    if na > 0: env[:na] = np.linspace(0, 1, na)
    if nd > 0: env[na:na+nd] = np.linspace(1, s_level, nd)
    if slen > 0: env[na+nd:na+nd+slen] = s_level
    if nr > 0: env[na+nd+slen:na+nd+slen+nr] = np.linspace(s_level, 0, nr)
    return env[:n]

def osc(f, n, wave="sine", detune=0.0):
    t = np.arange(n)/SR; f*f*(1+detune)
    if wave=="sine": return np.sin(2*np.pi*f*t)
    if wave=="tri":  return 2*np.abs(2*(f*t - np.floor(f*t+0.5)))-1
    if wave=="saw":  return 2*(f*t - np.floor(0.5+f*t))
    if wave=="sq":   return np.sign(np.sin(2*np.pi*f*t))
    return np.sin(2*np.pi*f*t)

def nse(n, amp=0.8): return np.random.randn(n)*amp
def hp(x, cut=7000):
    a=cut/(cut+SR); y=np.zeros_like(x); y[0]=x[0]
    for i in range(1,len(x)): y[i]=a*(y[i-1]+x[i]-x[i-1])
    return y

# 10 beat config: (tip, bpm, key_root_hz, scale_pitches, meter, hihat_vibe)
import numpy as np
BEATS = [
  ("sevdalinka",   78, 220.00, [0,3,5,7,10,12,10,7,5,3],  "3/4", "sparse"),   # A minor pentatonic w/ minor 3rd
  ("turbo_folk",  126, 349.23, [0,4,7,12,7,4,0,12],       "4/4", "bounce"),   # F major
  ("balkan_brass",104, 146.83, [0,3,5,6,7,10,12,10,7,6,5,3], "7/8", "staccato"), # D minor + augmented
  ("cocek",        142, 196.00, [0,2,3,5,7,8,10,12,10,8,7,5,3,2], "2/4", "staccato"), # G minor (harmonic minorish)
  ("kolo",        112, 329.63, [0,2,4,5,7,9,10,12,10,9,7,5,4,2], "7/8", "staccato"), # E minor
  ("ohrid",       118, 261.63, [0,4,7,11,7,4,0,7],        "4/4", "smooth"),  # C major w/ major 7th
  ("balkan_trap", 138, 233.08, [0,3,5,6,7,10,0,10,7,6,5,3], "4/4", "roll"),   # Bb minor
  ("novi_val",    128, 440.00, [0,4,7,14,7,4,0,14],        "4/4", "bounce"), # A major octave
  ("orthodox",     90, 146.83, [0,3,5,7,8,10,12,7,5,3],    "4/4", "drone"),  # D minor (phrygian flavor)
  ("modern_exyu", 120, 369.99, [0,2,3,5,7,8,10,0,10,8,7,5,3,2], "4/4", "roll"), # F# minor
]

def kick(sd, n):  # sub kick
    ns = s(n)
    t = np.arange(ns)/SR
    f = 70 + 130*np.exp(-t/0.045)
    y = np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t*17)
    y[:min(len(y), s(0.015))] += nse(s(0.015), 0.4)*np.exp(-np.arange(s(0.015))/SR*200)
    return y, ns

def snare(dur_beats, bpm, amp=0.55):
    ns = s(dur_beats*60/bpm)
    t = np.arange(ns)/SR
    body = np.sin(2*np.pi*190*t) * np.exp(-t*20)
    nz = hp(nse(ns))*np.exp(-t*22)*0.85
    return body*0.4 + nz

def hihat(dur_s, amp, open_=False):
    n = s(dur_s)
    nz = hp(nse(n)) * np.exp(-(80 if not open_ else 18)*np.arange(n)/SR)
    return nz * amp

def make_beat(idx, cfg=None):
    cfg = cfg or BEATS[idx]
    tip,bpm,root,scale,meter,vibe = cfg
    bea = 60.0/bpm
    bar = bea*4
    if meter == "3/4": bar = bea*3
    if meter == "7/8": bar = bea*7/2
    bars = 8
    total = s(bars*bar)
    m = np.zeros(total)
    # root note
    def n2f(idx):
        # scale degree in semitones from root
        return root * (2 ** (scale[idx%len(scale)]/12.0))
    # 808-ish sub bass hits per bar (root on beat 1, fifth/octave on 3)
    for b in range(bars):
        st = int(b*bar*SR)
        # kick on beat 1
        k,kn = kick(0.2, bpm)
        if st+kn <= total: m[st:st+kn] += k
        # sub
        f0 = root
        ns = s(bar*0.9)
        t = np.arange(ns)/SR
        # pitch glide glide bass
        sgn = np.sin(2*np.pi*np.cumsum(np.linspace(f0, f0/2, ns))/SR)
        sub = np.sin(2*np.pi*np.cumsum(np.linspace(f0/2, f0/2, ns))/SR)*0.5
        sig = (sgn+sub)*np.exp(-1.8*t)
        sig = np.tanh(sig*1.4)*0.45
        if st+ns <= total: m[st:st+ns] += sig[:ns]
        # hi-hats
        if vibe == "sparse":
            for hh in range(int(bars*bar/0.15)):
                t0 = int((b*bar + hh*0.07)*SR)
                if t0+ s(0.04) <= total: m[t0:t0+s(0.04)] += hihat(0.04, 0.16)
        elif vibe == "bounce":
            for hh in range(int(bars*4*bpm/60)):
                t0 = int((b*bar + hh*bea/4)*SR)
                if t0+s(0.025) <= total: m[t0:t0+s(0.025)] += hihat(0.025, 0.14)
        elif vibe == "staccato":
            for hh in range(int(bars*4*bpm/60)):
                t0 = int((b*bar + hh*bea/4)*SR)
                if t0+s(0.018) <= total: m[t0:t0+s(0.018)] += hihat(0.018, 0.13)
        elif vibe == "roll":
            for hh in range(int(bars*8*bpm/60)):
                t0 = int((b*bar + hh*bea/8)*SR)
                if t0+s(0.02) <= total: m[t0:t0+s(0.02)] += hihat(0.02, 0.11+0.04*(hh%3))
        elif vibe == "smooth":
            for hh in range(int(bars*2*bpm/60)):
                t0 = int((b*bar + hh*bea/2)*SR)
                if t0+s(0.08) <= total: m[t0:t0+s(0.08)] += hihat(0.08, 0.12)
        elif vibe == "drone":
            # slow drone pad
            ns2 = s(bar)
            t2 = np.arange(ns2)/SR
            pad_freq = root/2
            pad = np.sin(2*np.pi*pad_freq*t2)*0.06*np.exp(-t2*0.6)
            if b%2==0 and st+ns2<=total: m[st:st+ns2] += pad
            for hh in range(int(bars*2*bpm/60)):
                t0 = int((b*bar + hh*bea/2 + bea/4)*SR)
                if t0+s(0.025) <= total: m[t0:t0+s(0.025)] += hihat(0.025, 0.1)
        # snare on beat 3 (2 & 4 in 4/4; beat 3 in 3/4/7/8)
        sn_pos = st + int(bea*2*SR) if meter!="7/8" else st + int(bar*SR*3/4)
        sn = snare(0.2, bpm)
        if sn_pos+s(len(sn)/SR) <= total and len(sn)>0: m[sn_pos:sn_pos+len(sn)] += sn
        # melody pluck (scale degrees)
        for i,(off,pl_dur) in enumerate(zip(scale[:8], [0.4,0.3,0.5,0.25]*4)):
            if i*0.3+0.2 >= bar: break
            f = n2f(i)
            ns3 = s(pl_dur*bea*0.9)
            t3 = np.arange(ns3)/SR
            sig = osc(f, ns3, wave="tri")*0.18
            env = adsr(ns3, 0.01, 0.05, 0.4, 0.15)
            sig *= env
            t0 = int((b*bar + i*0.25*bar)*SR)
            if t0+ns3 <= total: m[t0:t0+ns3] += sig
    # master
    p = np.max(np.abs(m))
    if p>0: m = m/p
    m = np.tanh(m*0.95)*0.92
    m = (m*32767).astype(np.int16)
    return tip, bpm, m

def to_mp3(wav_path, mp3_path):
    if os.path.exists(mp3_path): return True
    r = subprocess.run(["ffmpeg","-y","-loglevel","error","-i",wav_path,"-ar","44100","-ac","1","-b:a","192k",mp3_path],
                       capture_output=True, text=True, timeout=60)
    return r.returncode == 0

def main():
    import numpy as _np
    globals()['np'] = _np
    if len(sys.argv) > 1 and sys.argv[1] == "--list":
        print(json.dumps(BEATS, indent=2))
        return
    # generate all 10
    results = []
    today = datetime.date.today().isoformat()
    for i,cfg in enumerate(BEATS):
        wav = os.path.join(SHOP_BEATS, f"beat_{today}_{i+1:02d}_{cfg[0]}.wav")
        mp3 = os.path.join(SHOP_BEATS, f"beat_{today}_{i+1:02d}_{cfg[0]}.mp3")
        tip, bpm, arr = make_beat(i, cfg)
        import wave
        with wave.open(wav, "w") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(arr.tobytes())
        ok = to_mp3(wav, mp3)
        results.append({"idx":i+1, "name":cfg[0], "bpm":bpm, "wav":os.path.getsize(wav),
                        "mp3": os.path.getsize(mp3) if os.path.exists(mp3) else 0, "mp3_ok":ok})
        print(f"[{i+1:2d}/{len(BEATS)}] {cfg[0]:16s} {bpm} BPM  ->  wav {os.path.getsize(wav)//1024}KB  mp3 {os.path.getsize(mp3)//1024 if os.path.exists(mp3) else 0}KB  ok={ok}")
    print("\n=== SUMMARY ===")
    print(json.dumps({"today": today, "total": len(results), "results": results}, indent=2))

if __name__ == "__main__":
    import numpy as np
    main()
