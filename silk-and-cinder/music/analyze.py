"""Audit the Music Library entry and extract synchronized features from the recording.

Requires Python 3.10+, NumPy, SciPy, Matplotlib and FFmpeg on PATH.
python music/analyze.py --cache /tmp/silk-and-cinder-audio
Downloaded audio and full catalog remain in the selected scratch directory.
"""
import argparse
import base64
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import urllib.request
import zlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import find_peaks

ROOT = Path(__file__).resolve().parent
SONG = 10003271
CDN = "https://geometrydashfiles.b-cdn.net/music/"
FS = 12000
HOP = 60
CLASSES = "C C# D D# E F F# G G# A A# B".split()


def fetch(url, target):
    if not target.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "SilkAndCinderScore/1.0"})
        with urllib.request.urlopen(request, timeout=45) as response:
            target.write_bytes(response.read())
    return target.read_bytes()


def save(name, data):
    (ROOT / name).write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n")


def measure(cache):
    score = json.loads((ROOT / "score.json").read_text())
    song, offset, duration, beat = (score[k] for k in ("song", "offset", "duration", "beat"))
    assert song == SONG
    catalog_url = CDN + "musiclibrary.dat"
    media_url = CDN + f"{song}.ogg"
    packed = fetch(catalog_url+"?full=1", cache/"full.dat")
    version, artists, songs, tags = zlib.decompress(base64.urlsafe_b64decode(packed+b"===")).decode("latin1").split("|")
    def entry(table, key):
        return next(r.split(",") for r in table.split(";") if r.startswith(str(key)+","))
    song_row = entry(songs, song)
    artist_row = entry(artists, song_row[2])
    tag_ids = [int(tag) for tag in song_row[5].strip(".").split(".") if tag]
    music = cache/f"{song}.ogg"
    audio_bytes = fetch(media_url, music)
    assert len(audio_bytes) == int(song_row[3]) and song_row[1] == score["title"]
    assert artist_row[1] == score["artist"]
    metadata = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration,size:stream=codec_name,sample_rate,channels", "-of", "json", str(music)]))
    evidence = dict(catalog_url=catalog_url, media_url=media_url, catalog_revision=int(version),
                    catalog_sha256=hashlib.sha256(packed).hexdigest(), song_record=song_row,
                    artist_record=artist_row, tags=[entry(tags, tag)[1] for tag in tag_ids],
                    audio_sha256=hashlib.sha256(audio_bytes).hexdigest(), **metadata)
    save("catalog-evidence.json", evidence)

    y = np.frombuffer(subprocess.check_output([
        "ffmpeg","-loglevel","error","-i",str(music),"-ac","1","-ar",str(FS),"-f","f32le","-"
    ]), dtype="<f4")
    win = 600
    frames = np.lib.stride_tricks.sliding_window_view(y,win)[::HOP]
    spec = np.abs(np.fft.rfft(frames * np.hanning(win),axis=1)).astype("f4")
    frequency = np.fft.rfftfreq(win, 1/FS)
    clock = (np.arange(len(spec))*HOP+win/2)/FS
    rms = np.sqrt((frames**2).mean(axis=1))
    log_spectrum = np.log1p(2*spec)
    flux = np.maximum(0, np.diff(log_spectrum, axis=0, prepend=log_spectrum[0:1]))
    onset = .55*flux[:,1:12].mean(1) + .45*flux[:,12:90].mean(1)
    tempo_range = np.arange(70,206)
    # Where the underlying attack grid is stable, its complex phases sum coherently.
    phase_score = np.array([abs(np.sum(onset*np.exp(2j*np.pi*clock*b/60))) for b in tempo_range])
    ranked = np.argsort(phase_score)[::-1][:5]
    active = (clock>=offset) & (clock<offset+duration)
    locals_ = clock[active]-offset
    on = onset[active]
    quantile = np.percentile(on,95)

    # Long-window harmonic estimate, using the time/frequency median masks
    # to suppress wide-band percussion before pooling chroma.
    win_long, hop_long = 2048, 120
    long_frames = np.lib.stride_tricks.sliding_window_view(y[int(offset*FS):int((offset+duration+.25)*FS)],win_long)[::hop_long]
    mag = abs(np.fft.rfft(long_frames*np.hanning(win_long),axis=1)).astype("f4")
    hz = np.fft.rfftfreq(win_long, 1/FS)
    harmonic = median_filter(mag, size=(21,1))
    percussive = median_filter(mag,size=(1,29))
    pitched = mag * harmonic**2/(harmonic**2+percussive**2+1e-8)
    chroma = np.zeros((len(pitched),12))
    for midi in range(45,89):
        center = 440*2**((midi-69)/12)
        # Triangular weights exclude neighboring notes in the melody register.
        distance = abs(12*np.log2(np.maximum(1,hz)/center))
        weight = np.maximum(0,1-distance)
        if weight.sum():
            chroma[:,midi%12] += (pitched*weight).sum(axis=1)/weight.sum()
    chroma_clock = (np.arange(len(pitched))*hop_long+win_long/2)/FS
    bars = []
    for bar in range(round(duration/(4*beat))):
        a,b = bar*4*beat,(bar+1)*4*beat
        mask = (clock>=offset+a)&(clock<offset+b)
        power = np.mean(spec[mask]**2,axis=0)
        h = chroma[(chroma_clock>=a)&(chroma_clock<b)].mean(0)
        h /= max(1e-9,np.sum(h))
        bars.append(dict(bar=bar+1,local_s=round(a,4),
                         rms_dbfs=round(float(20*np.log10(max(1e-9,np.sqrt(np.mean(rms[mask]**2))))),2),
                         low_share=round(float(power[frequency<200].sum()/power.sum()),4),
                         treble_share=round(float(power[frequency>=2200].sum()/power.sum()),4),
                         spectral_center_hz=round(float(np.sum(frequency*power)/power.sum()),1),
                         primary_pitch_classes=" ".join(CLASSES[i] for i in np.argsort(h)[::-1][:3]),
                         chroma=[round(float(v),4) for v in h]))

    peaks = find_peaks(on,distance=9,prominence=.015)[0]
    events = []
    for n in range(round(2*duration/beat)):
        target = n*beat/2
        local = peaks[abs(locals_[peaks]-target)<.057]
        if len(local):
            at = local[np.argmax(on[local])]
            t, weight = float(locals_[at]),float(on[at]/quantile)
        else:
            t,weight = None,0.0
        events.append([n,round(target,4),round(offset+target,4),round(t,4) if t else None,round(weight,3)])
    with (ROOT/"subdivisions.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["eighth_note_index","level_seconds","song_seconds","nearest_peak_level_seconds","relative_peak_strength"])
        writer.writerows(events)
    save("features.json",dict(sample_rate=FS,hop_ms=HOP/FS*1000,
         tempo_scan_top_bpm=[int(tempo_range[i]) for i in ranked],
         tempo_scan_strength=[round(float(phase_score[i]/phase_score[ranked[0]]),4) for i in ranked],
         bars=bars))

    fig,(ax,pitch)=plt.subplots(2,1,figsize=(12.5,4.7),height_ratios=(1.1,1),sharex=True,layout="constrained")
    fig.patch.set_facecolor("#182438")
    for a in (ax,pitch):
        a.set_facecolor("#222f42")
        a.tick_params(colors="#e9e5dc",length=2,labelsize=8)
        for spine in a.spines.values():
            spine.set_visible(False)
    ax.fill_between(locals_,np.maximum(-50,20*np.log10(np.maximum(rms[active],1e-6))),-50,color="#bda6d9",alpha=.85)
    ax.set_ylabel("RMS / dBFS",color="#e9e5dc")
    ax.set_ylim(-50,0)
    for s in score["bounds"][1:-1]:
        for a in (ax,pitch): a.axvline(s,ls="--",lw=.8,color="#f5d7ad")
    pitch.imshow(chroma.T/np.maximum(.01,chroma.max(1)),origin="lower",extent=(chroma_clock[0],chroma_clock[-1],-.5,11.5),
                 aspect="auto",cmap="magma",interpolation="nearest",vmin=0,vmax=1,zorder=0)
    pitch.set_yticks([0,2,4,5,7,9,11], [CLASSES[i] for i in [0,2,4,5,7,9,11]])
    pitch.set_xlabel("Level time / seconds",color="#e9e5dc")
    pitch.set_ylabel("Pitch class",color="#e9e5dc")
    pitch.set_xlim(0,duration)
    ax.set_title("Metamorphosis  /  Intersonic Sound      •      score for Silk and Cinder",color="#f2e8d9",loc="left",size=13)
    fig.savefig(ROOT/"score-study.png",dpi=145)
    plt.close(fig)


if __name__=="__main__":
    arguments=argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("--cache",required=True,type=Path)
    args=arguments.parse_args()
    args.cache.mkdir(parents=True,exist_ok=True)
    measure(args.cache)
