import sys,subprocess,json
src,dst=sys.argv[1],sys.argv[2]; cuts=json.loads(sys.argv[3])
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src],capture_output=True,text=True).stdout)
keep=[];t=0
for a,b in sorted(cuts):
  if a>t: keep.append((t,a))
  t=max(t,b)
if t<dur: keep.append((t,dur))
fc='';lab=''
for i,(a,b) in enumerate(keep):
  d=b-a; fc+=f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d-0.02:.3f}:d=0.02[s{i}];"; lab+=f"[s{i}]"
fc+=f"{lab}concat=n={len(keep)}:v=0:a=1{(","+sys.argv[4]) if len(sys.argv)>4 else ""}[o]"
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-filter_complex',fc,'-map','[o]','-ac','1','-ar','44100','-b:a','128k',dst],check=True)
# mapa de tempo: original -> final
print(json.dumps(keep))
