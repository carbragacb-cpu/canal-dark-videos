import json, sys, base64, urllib.request, os, subprocess
# Narracao do canal dark via API Gemini (voz Mako), sem passar pelo AI Studio.
# uso: python3 tts.py texto.txt saida.wav   (chave em ~/.secrets/gemini_key ou env GEMINI_KEY)
# Depois: rodar asr.py e trim_lead.py (o modelo as vezes le a instrucao de estilo no inicio).
txt = open(sys.argv[1]).read().strip(); out = sys.argv[2]
key = os.environ.get('GEMINI_KEY') or open(os.path.expanduser('~/.secrets/gemini_key')).read().strip()
STYLE = ("Narrador brasileiro jovem de vídeos curtos de notícias no TikTok, português do Brasil com sotaque "
         "paulista neutro, tom conversacional e energético, ritmo rápido, firme e indignado na medida, "
         "como quem conta uma notícia pra um amigo")
body = {"contents": [{"parts": [{"text": STYLE + ":\n\n" + txt}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": os.environ.get('VOICE', 'Mako')}}}}}
m = os.environ.get('MODEL', 'gemini-3.8-flash-tts')
r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                           json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": key})
d = json.load(urllib.request.urlopen(r, timeout=300))
p = d['candidates'][0]['content']['parts'][0]['inlineData']
raw = base64.b64decode(p['data']); mt = p.get('mimeType', '')
if 'wav' in mt:
    open(out, 'wb').write(raw)
else:
    rate = ([x.split('=')[1] for x in mt.split(';') if 'rate=' in x] or ['24000'])[0]
    open(out + '.pcm', 'wb').write(raw)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', rate, '-ac', '1', '-i', out + '.pcm', out], check=True)
    os.remove(out + '.pcm')
print(mt, os.path.getsize(out))
