"""Generate the three original, non-verbal Liska voice motifs (not text-to-speech)."""
from pathlib import Path
from scipy import signal
from scipy.io import wavfile
import numpy as np

SR=24000
F={'a':(755,1280,2770),'e':(470,2060,2840),'i':(310,2320,3160),
   'o':(470,880,2670),'u':(330,740,2420),'m':(255,1230,2350),'r':(360,1580,2580)}
LINES={
    'watch': [('m',.09,197,185),('e',.13,185,208),('a',.19,207,172),('_',.115,0,0),('r',.06,180,185),('o',.18,185,214),('u',.15,211,182)],
    'warn':  [('r',.07,192,209),('a',.19,208,240),('e',.12,242,208),('_',.08,0,0),('m',.08,190,228),('i',.17,227,216),('a',.19,215,164)],
    'warm':  [('m',.10,188,198),('o',.16,198,219),('u',.13,218,191),('_',.11,0,0),('m',.07,181,185),('e',.14,185,200),('a',.21,201,158)],
}
def clip(items, seed):
    rng=np.random.default_rng(seed); chunks=[]; phase=0
    for v,length,begin,end in items:
        n=int(SR*length);t=np.arange(n)/SR; p=t/length
        if v=='_':
            chunks.append(np.zeros(n));continue
        pitch=begin+(end-begin)*p+2.3*np.sin(2*np.pi*5.2*t)+.85*np.sin(2*np.pi*21*t)
        run=phase+np.cumsum(pitch)*(2*np.pi/SR); phase=run[-1]%(2*np.pi)
        impulse=sum((np.cos(k*run)/k**1.18) for k in range(1,38))
        breath=signal.sosfilt(signal.butter(2,[900,3950],btype='bandpass',fs=SR,output='sos'),rng.normal(0,1,n))
        src=impulse*.47+breath*(.045 if v not in 'mr' else .073)
        if v=='r':src*=.82+.18*np.sin(2*np.pi*23*t)
        layers=[]
        for hz,bw,gain in zip(F[v],[115,170,260],[1,.48,.20]):
            b,a=signal.iirpeak(hz,hz/bw,fs=SR); layers.append(signal.lfilter(b,a,src)*gain)
        env=np.sin(np.pi*np.clip(p,0,1))**.61
        chunks.append(sum(layers)*env*(.64 if v in 'mr' else 1))
    voice=np.r_[np.zeros(int(.035*SR)),np.concatenate(chunks),np.zeros(int(.10*SR))]
    # A very short quiet reflection, not a long competing music/echo layer.
    voice[936:]+=voice[:-936]*.075
    voice=signal.sosfilt(signal.butter(2,115,'highpass',fs=SR,output='sos'),voice)
    voice=np.tanh(voice*2.7);voice*=.51/max(abs(voice))
    return np.int16(voice*32767)
if __name__=='__main__':
    dst=Path(__file__).resolve().parents[1]/'ember/liska-voice'
    for i,(name,melody) in enumerate(LINES.items()):
        wavfile.write(dst/(name+'.wav'),SR,clip(melody,81+i))
