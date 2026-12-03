import subprocess, json, sys
S="/tmp/claude-0/s/443366279345/scratchpad"
V="/root/.claude/uploads/a6ccd5c8-7a0f-502d-b24a-1c5a24f2d061/df22c0d8-Jumia_Incubation_J1_Bienvenue_9x16.mp4"
OUT=sys.argv[1]
TEMPO=1.06; LEAD=0.35; TAIL=0.5
vcuts=[0,11,24,44,56,63,71,75]
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
vd=[dur(f"{S}/seg/v{i}.wav")/TEMPO for i in range(7)]
fc=[]; t=0; starts=[]; secs=[]
for i in range(7):
    a,b=vcuts[i],vcuts[i+1]; L=b-a
    T=max(L, vd[i]+LEAD+TAIL)
    f=min(T/L,1.2); hold=T-L*f
    m=a+0.65*L
    fc.append(f"[0:v]trim={a}:{m:.3f},setpts=(PTS-STARTPTS)*{f:.4f},fps=30,tpad=stop_mode=clone:stop_duration={hold:.3f}[p{i}];"
              f"[0:v]trim={m:.3f}:{b},setpts=(PTS-STARTPTS)*{f:.4f},fps=30[q{i}];[p{i}][q{i}]concat=n=2:v=1:a=0[s{i}]")
    starts.append(t+LEAD); secs.append((t,T,f,hold)); t+=T
total=t
fc.append("".join(f"[s{i}]" for i in range(7))+"concat=n=7:v=1:a=0,format=yuv420p[vout]")
# voice: pro chain on each section, delayed to its slot
chain=(f"atempo={TEMPO},equalizer=f=120:t=q:w=1:g=1.5,equalizer=f=250:t=q:w=1.2:g=-2.5,"
       "equalizer=f=3200:t=q:w=1:g=2.5,treble=g=2:f=9000,deesser=i=0.4:m=0.5:f=0.5,"
       "acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=3dB:knee=4")
for i in range(7):
    fc.append(f"[{i+1}:a]{chain},aresample=48000,adelay={int(starts[i]*1000)}:all=1[a{i}]")
fc.append("".join(f"[a{i}]" for i in range(7))+f"amix=inputs=7:normalize=0,apad,atrim=0:{total:.3f},"
          "loudnorm=I=-16:TP=-1.5:LRA=7,aresample=48000,aformat=channel_layouts=stereo,asplit[vsc][voice]")
# music: original 0-71 then loop 11-71 to fill, outro 71-75 at end
mainlen=secs[6][0]+0.5
fc.append(f"[8:a]atrim=0:71,asetpts=N/SR/TB[m1];[8:a]atrim=11:71,asetpts=N/SR/TB[m2];"
          f"[m1][m2]acrossfade=d=1.5[mm];[mm]atrim=0:{mainlen:.3f}[mmain];"
          f"[8:a]atrim=70.5:75,asetpts=N/SR/TB[mout];[mmain][mout]acrossfade=d=0.5,apad,atrim=0:{total:.3f},"
          f"afade=t=out:st={total-1.2:.3f}:d=1.2,volume=-4dB,aformat=sample_rates=48000:channel_layouts=stereo[music]")
fc.append("[music][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350:makeup=1[duck]")
fc.append("[duck][voice]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=0[aout]")
cmd=["ffmpeg","-v","error","-y","-i",V]+sum([["-i",f"{S}/seg/v{i}.wav"] for i in range(7)],[])+["-i",V,
     "-filter_complex",";".join(fc),"-map","[vout]","-map","[aout]","-c:v","libx264","-preset","medium","-crf","18",
     "-c:a","aac","-b:a","192k","-movflags","+faststart",OUT]
for s in secs: print("start=%.2f len=%.2f slow=%.2f hold=%.2f"%s)
print("total",round(total,2))
subprocess.run(cmd,check=True)
