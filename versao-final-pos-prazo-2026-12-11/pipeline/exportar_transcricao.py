# Converte a saída de transcrever_blocos.py para o formato da pasta transcricao-bruta (json/srt/txt), sem alterar o texto.
import json,sys,subprocess
src,mp3,stem=sys.argv[1],sys.argv[2],sys.argv[3]
seg=json.load(open(src))
dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',mp3],capture_output=True,text=True).stdout)
import faster_whisper
out={"tool":"faster-whisper","tool_version":faster_whisper.__version__,"model":"large-v3-turbo","language":"pt","duration":round(dur,2),
 "audio":f"{mp3.split('/')[-1]} (decodificado para 16 kHz mono)",
 "options":{"beam_size":5,"word_timestamps":True,"vad_filter":False,"blocos_nas_pausas":True,"bloco_max_s":12,"bloco_min_s":3,
  "num_blocos":len({tuple(s['chunk']) for s in seg}),"condition_on_previous_text":False,"compute_type":"int8"},
 "segments":[{"id":i+1,"start":s['start'],"end":s['end'],"text":s['text'],
   "words":[{"start":w[1],"end":w[2],"word":w[0],"probability":w[3]} for w in s['words']]} for i,s in enumerate(seg)]}
json.dump(out,open(stem+'.json','w'),ensure_ascii=False,indent=1)
def t(x): h=int(x//3600); m=int(x%3600//60); s=x%60; return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s-int(s))*1000)):03d}".replace(',1000',',999')
open(stem+'.srt','w').write(''.join(f"{i+1}\n{t(s['start'])} --> {t(s['end'])}\n{s['text']}\n\n" for i,s in enumerate(seg)))
open(stem+'.txt','w').write(''.join(s['text']+'\n' for s in seg))
print(len(seg),'segmentos')
