# Corta a leitura da instrucao de estilo que o TTS as vezes narra no inicio.
# uso (na pasta do video, depois de rodar asr.py): python3 /home/claude/trim_lead.py  -> se cortar, rode asr.py de novo
import json,subprocess,os
w=json.load(open('words.json')); s=w[0]['start']
if s>0.6:
    subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',f'{max(0,s-0.12):.2f}','-i','audio/raw.wav','-c','copy','audio/raw_t.wav'],check=True)
    os.replace('audio/raw_t.wav','audio/raw.wav'); print('cortado', round(s,2),'s -> rode asr.py de novo')
else: print('ok, sem corte')
