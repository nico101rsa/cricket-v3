"""Synthesises the soundtrack (no samples): crowd, footsteps, bat, roar, fireworks.
Usage: python3 make_audio.py   -> audio.mp3   (needs numpy, ffmpeg)
Cue times are playback seconds; render.mjs prints them if the timing in index.html changes."""
import numpy as np, subprocess, sys
SR=44100; DUR=17.617; REL,BOUNCE,HIT,LAND,CUT=5.221,5.757,7.327,12.619,14.182
rng=np.random.default_rng(3); N=int(SR*DUR); t=np.arange(N)/SR; out=np.zeros((N,2))
def band(n,lo,hi):
    f=np.fft.rfftfreq(n,1/SR); s=np.fft.rfft(rng.standard_normal(n))*np.exp(-(np.log((f+1)/np.sqrt(lo*hi))/np.log(hi/lo)*1.6)**2)
    x=np.fft.irfft(s,n); return x/np.abs(x).max()
def env(*k): return np.interp(t,*zip(*k))
def put(x,at,g,pan=0):
    i=int(at*SR); x=x[:N-i]; out[i:i+len(x)]+=np.outer(x*g,[1-max(pan,0),1+min(pan,0)])
# crowd: murmur rising through the run-up, hush, gasp, roar
wob=1+.25*np.interp(t,np.arange(0,DUR+1,.17),rng.uniform(-1,1,len(np.arange(0,DUR+1,.17))))
for c in (0,1):
    out[:,c]+=band(N,220,900)*wob*env((0,.16),(3,.22),(REL,.34),(REL+.5,.13),(HIT,.1),(HIT+.5,.32),(LAND-.8,.5),(LAND,.8),(LAND+.6,1.05),(CUT,.9),(DUR-.5,.6),(DUR,0))
    out[:,c]+=band(N,900,3200)*wob*env((0,.03),(REL,.07),(HIT,.02),(HIT+.6,.1),(LAND-.4,.2),(LAND+.4,.55),(CUT,.45),(DUR,0))
for i in range(80): # whistles and shouts
    a=LAND+rng.uniform(-.2,4.2); n=int(SR*rng.uniform(.15,.5)); u=np.arange(n)/SR
    if i%4==0: x=np.sin(2*np.pi*np.cumsum(rng.uniform(1900,2700)+500*np.sin(np.pi*u/u[-1]))/SR); g=.035
    else: f0=rng.uniform(260,620); x=sum(np.sin(2*np.pi*f0*k*(u+.012*np.sin(9*u)))/k**1.3 for k in range(1,7)); g=.022
    put(x*np.sin(np.pi*u/u[-1]).clip(0)**.7,min(a,DUR-.6),g,rng.uniform(-.8,.8))
def hit(d,lo,hi,dec): n=int(SR*d); return band(n,lo,hi)*np.exp(-np.arange(n)/SR*dec)
for k,s in enumerate([.5,.98,1.4,1.77,2.1,2.4,2.68,2.95,3.21,3.46,3.71,3.96,4.506,4.959]): put(hit(.12,70,260,45),s,.16+.03*k,-.2)
# whoosh into slow motion, bounce, heartbeat
n=int(SR*2.1); u=np.linspace(0,1,n); put(band(n,90,420)*np.sin(np.pi*u**.6)**2,REL,.5)
put(hit(.25,60,500,24),BOUNCE,.8)
for s in (HIT-1.2,HIT-.95,HIT-.5,HIT-.25): v=np.arange(int(SR*.3))/SR; put(np.sin(2*np.pi*(48*v+9*(1-np.exp(-v*25))/25*6))*np.exp(-v*14),s,.55)
# crack of the bat: click + wooden ring + low thump + stadium echo
v=np.arange(int(SR*.5))/SR; crack=.9*rng.standard_normal(len(v))*np.exp(-v*260)+sum(a*np.sin(2*np.pi*f*v)*np.exp(-v*d) for f,a,d in((430,.8,38),(910,.6,55),(1630,.4,75),(75,1,16)))
for d,g in((0,1.15),(.19,.22),(.33,.13),(.52,.07)): put(crack,HIT+d,g,.3 if d else 0)
n=int(SR*1.2); u=np.linspace(0,1,n); put(band(n,400,2200)*u**.3*np.exp(-u*4),HIT+.5,.35,.4)
for i in range(16): put(hit(1.1,45,300,4.5),LAND+.15+i*.29,.5*rng.uniform(.6,1),rng.uniform(-.6,.6)); put(hit(.7,2500,8000,6),LAND+.3+i*.29,.09,rng.uniform(-.6,.6))
for s in(LAND,CUT+.05,CUT+.8): put(hit(.8,180,1500,4),s,.45)
out*=env((0,0),(.3,1),(DUR-.5,1),(DUR,0))[:,None]; out=np.tanh(out*1.25)*.86
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a','160k','audio.mp3'],input=out.astype('<f4').tobytes(),check=True)
