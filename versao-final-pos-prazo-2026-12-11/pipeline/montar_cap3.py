# Aplica plan/cuts.json no original e gera o mp3 final normalizado (-19 LUFS, pico <= -1.5 dBTP).
import json,subprocess,sys,re
src='/mnt/project-files/capítulo 03- nova gravação.m4a'; out=sys.argv[1]
cuts=json.load(open('plan/cuts.json'))
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src],capture_output=True,text=True).stdout)
keep=[];t=0
for a,b,*_ in sorted(cuts):
  if a>t: keep.append((round(t,3),round(a,3)))
  t=max(t,min(b,dur))
if t<dur-0.05: keep.append((round(t,3),dur))
json.dump(keep,open('plan/keep.json','w'))
fc=''
for i,(a,b) in enumerate(keep):
  d=b-a; fc+=f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d-0.02:.3f}:d=0.02[s{i}];"
fc+=''.join(f'[s{i}]' for i in range(len(keep)))+f"concat=n={len(keep)}:v=0:a=1,pan=mono|c0=0.5*c0+0.5*c1[o]"
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-filter_complex',fc,'-map','[o]','-c:a','pcm_f32le','tmp-cortado.wav'],check=True)
p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i','tmp-cortado.wav','-af','loudnorm=I=-19:TP=-2:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
m=json.loads(p[p.rindex('{'):p.rindex('}')+1])
ln=f"loudnorm=I=-19:TP=-2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
subprocess.run(['ffmpeg','-v','error','-y','-i','tmp-cortado.wav','-af',ln+',aresample=44100,alimiter=limit=0.8:level=false','-ac','1','-ar','44100','-b:a','128k',out],check=True)
print('entrada',m['input_i'],'LUFS; trechos mantidos',len(keep),'; duração final',round(sum(b-a for a,b in keep),1))
