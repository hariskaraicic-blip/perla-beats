#!/usr/bin/env python3
"""Synthesize a trap beat (instrumental) with numpy — no samples, no cloud.
Outputs beat.wav (looped ~2:17). Tune BPM/key/melody via the constants below.
Usage: python3 make_trap_beat.py [outfile.wav]
"""
import sys, numpy as np, wave, os

SR = 44100
def s(t): return int(SR*t)

def adtsr(n, a=0.005, d=0.05, s_level=0.7, r=0.1, total=None, sustain_frac=0.6):
    total = total or n
    na, nd = s(a), s(d); nr = s(r)
    sustain_len = n - na - nd - nr
    if sustain_len < 0:
        sustain_len = max(1, int(n*sustain_frac)); nr = max(0, n-na-nd-sustain_len)
    env = np.ones(n)
    env[:na] = np.linspace(0,1,na) if na>0 else 1
    if nd>0: env[na:na+nd] = np.linspace(1,s_level,nd)
    if sustain_len>0: env[na+nd:na+nd+sustain_len] = s_level
    if nr>0:
        st=na+nd+sustain_len; env[st:st+nr] = np.linspace(s_level,0,nr)
    return env[:n]

def osc(freq, n, wave="sine", detune=0.0):
    t = np.arange(n)/SR; f = freq*(1+detune)
    if wave=="sine": return np.sin(2*np.pi*f*t)
    if wave=="tri": return 2*np.abs(2*(f*t - np.floor(f*t+0.5)))-1
    if wave=="saw": return 2*(f*t - np.floor(0.5+f*t))
    if wave=="sq": return np.sign(np.sin(2*np.pi*f*t))
    return np.sin(2*np.pi*f*t)

def noise(n, amp=1.0): return np.random.randn(n)*amp

def hz_hp(x, cut=7000):
    a=cut/(cut+SR); y=np.zeros_like(x); y[0]=x[0]
    for i in range(1,len(x)): y[i]=a*(y[i-1]+x[i]-x[i-1])
    return y

# ---- structure ----
BPM = 140
BEAT = 60.0/BPM; BAR = BEAT*4; bars = 8
loop_len = s(bars*BAR)
master = np.zeros(loop_len)

rvb_n = s(1.4); rvb_ir = noise(rvb_n)*np.exp(-np.linspace(0,7,rvb_n))

def place(sig, start):
    end = min(start+len(sig), len(master))
    if start >= len(master): return
    master[start:end] += sig[:end-start]

def m808(freq, start, dur, amp=0.9):
    n = s(dur); t = np.arange(n)/SR
    f0 = freq*2**(7/12)
    glide = np.exp(np.log(freq/f0)*(1-np.exp(-t/0.04))); f = f0*glide
    sgn = np.sin(2*np.pi*np.cumsum(f)/SR)
    sub = np.sin(2*np.pi*np.cumsum(f/2)/SR)*0.5
    sig = (sgn+sub)*np.exp(-2.2*t); sig = np.tanh(sig*1.6)
    env = adtsr(n, a=0.01, d=0.05, s_level=0.85, r=0.15, total=n)
    out = np.zeros(loop_len); out[start:start+n] = sig*env*amp
    return out

def kick(start, amp=1.0):
    n=s(0.22); t=np.arange(n)/SR
    f=50+150*np.exp(-t/0.04); sgn=np.sin(2*np.pi*np.cumsum(f)/SR)
    click=noise(s(0.01))*np.exp(-np.arange(s(0.01))/SR*200)*0.6
    env=np.exp(-t*16); sig=sgn*env
    out=np.zeros(loop_len); out[start:start+n]=sig*amp
    out[start:start+s(0.01)]+=click[:s(0.01)]; return out

def snare(start, amp=0.7):
    n=s(0.22); t=np.arange(n)/SR
    body=np.sin(2*np.pi*190*t); nz=hz_hp(noise(n))*(np.exp(-t*22))
    sig=(body*np.exp(-t*12)*0.4 + nz*0.8)
    out=np.zeros(loop_len); out[start:start+n]=sig*amp; return out

def hat(start, dur=0.035, amp=0.3, open=False):
    n=s(dur if not open else 0.16); t=np.arange(n)/SR
    nz=hz_hp(noise(n))*np.exp(-(50 if not open else 11)*t)
    out=np.zeros(loop_len); out[start:start+n]=nz*amp; return out

# 808 bass (A minor roots)
roots = [110.0, 130.81, 164.81, 98.0]
for b in range(bars):
    f = roots[b%4]
    place(m808(f, s(b*BAR), BAR*0.95, amp=0.85), s(b*BAR))
    place(m808(f, s(b*BAR+BEAT*2.5), BEAT*1.2, amp=0.6), s(b*BAR+BEAT*2.5))

# drums
for b in range(bars):
    place(kick(s(b*BAR), 0.95), s(b*BAR))
    place(kick(s(b*BAR+BEAT*2.5), 0.8), s(b*BAR+BEAT*2.5))
    place(snare(s(b*BAR+BEAT), 0.65), s(b*BAR+BEAT))
    place(snare(s(b*BAR+BEAT*3), 0.65), s(b*BAR+BEAT*3))
    for h in range(16):
        t0=s(b*BAR + h*BEAT/4); amp = 0.28 if h%4!=2 else 0.18
        place(hat(t0, dur=0.03, amp=amp), t0)
    if b%2==1:
        for r in range(6):
            ht=s(b*BAR+BEAT*3 + r*BEAT/8); place(hat(ht, dur=0.02, amp=0.22), ht)

# melody (A minor pentatonic pluck)
def pluck(freq, start, dur, amp=0.3, wave="tri"):
    n=s(dur); o=osc(freq,n,wave=wave); o2=osc(freq*2.001,n,wave="sine")*0.15
    env=adtsr(n,a=0.005,d=0.18,s_level=0.3,r=0.25,total=n); return (o+o2)*env*amp

A4=440.0;C5=523.25;D5=587.33;E5=659.25;G5=783.99;A5=880.0
phrase=[(A4,0,0.5),(E5,0.5,0.5),(C5,1,0.5),(G5,1.5,0.5),(A5,2,0.5),(G5,2.5,0.5),
        (E5,3,0.5),(D5,3.5,0.5),(C5,4,0.5),(E5,4.5,0.5),(A4,5,0.5),(C5,5.5,0.5),
        (E5,6,0.5),(D5,6.5,0.5),(C5,7,1.0)]
for b in range(bars):
    for (f,off,dur) in phrase:
        st=s(b*BAR + off*BEAT); sig=pluck(f, st, dur*BEAT*0.95, amp=0.26)
        place(sig, st)
        wet=np.convolve(sig, rvb_ir)[:len(sig)]*0.22; place(wet, st)

# pad chord (Am)
for b in range(0,bars,2):
    st=s(b*BAR); n=s(BAR*1.8); pad=np.zeros(n)
    for cf in [A4/2,C5/2,E5/2]:
        pad+=osc(cf,n,wave="sine")*0.5; pad+=osc(cf*1.005,n,wave="sine")*0.5
    env=adtsr(n,a=0.3,d=0.2,s_level=0.5,r=0.6,total=n); pad=pad*env*0.07; place(pad, st)

# master
master = np.tanh(master*1.1)
peak=np.max(np.abs(master))
if peak>0: master/=peak
master *= 0.92
full = np.tile(master, 10)
fade=s(1.0); full[-fade:]*=np.linspace(1,0,fade)
full = np.int16(full*32767)
out = sys.argv[1] if len(sys.argv)>1 else "beat.wav"
with wave.open(out,"w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(full.tobytes())
print("wrote", out, round(len(full)/SR,1), "sec")
