# Versão 2: corta trecho por trecho (rápido, pouca memória). Rode depois de parar a célula anterior.
import subprocess, os, shutil
IN = '/content/in.mp4'
segs = [(56.6,71.8),(74.5,88.3),(114.4,147.7),(156.6,178.4),(210.4,212.7),(221.5,231.0),(231.7,251.3),(263.8,277.7),(282.7,288.9),(298.8,303.9),(310.2,312.95),(313.8,329.0),(331.1,337.4),(337.6,357.0),(358.5,374.0),(403.1,421.8),(450.6,458.0),(460.3,493.1),(506.6,512.4),(513.3,525.2),(534.7,536.0),]
os.makedirs('/content/seg', exist_ok=True)
lista = []
for i, (a, b) in enumerate(segs):
    d = b - a
    out = f'/content/seg/{i:02d}.mp4'
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(a),'-i',IN,'-t',f'{d:.3f}',
        '-vf',"fps=30,scale='min(1280,iw)':-2",
        '-af',f'afade=t=in:d=0.03,afade=t=out:st={d-0.03:.3f}:d=0.03',
        '-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p',
        '-c:a','pcm_s16le','-ar','48000', out.replace('.mp4','.mov')], check=True)
    lista.append(f"file '{out.replace('.mp4','.mov')}'")
    print(f'trecho {i+1}/{len(segs)} ok', flush=True)
open('/content/seg/lista.txt','w').write('\n'.join(lista))
r = subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i','/content/seg/lista.txt',
    '-c:v','copy','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-c:a','aac','-b:a','128k','-ar','48000',
    '-movflags','+faststart','/content/pitch-gravado.mp4'], capture_output=True, text=True)
print('codigo:', r.returncode, r.stderr[-1500:])
shutil.copy('/content/pitch-gravado.mp4', '/content/drive/MyDrive/AED S.O/pitch-gravado.mp4')
subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size','-of','default=nw=1','/content/pitch-gravado.mp4'])
print('Salvo no Drive em AED S.O/pitch-gravado.mp4 e em /content/pitch-gravado.mp4')
