import os,json,time,requests
from pathlib import Path
p=Path(__file__).parent
key=os.environ['GROQ_API_KEY']; model=os.environ['GROQ_MODEL']
rows=[json.loads(s) for s in (p/'dataset.jsonl').read_text(encoding='utf-8').splitlines()]
with (p/'results.jsonl').open('w',encoding='utf-8') as f:
 for mode in ('zero','few'):
  for q in rows:
   messages=[{'role':'system','content':'Answer in the question language about digital certificates. Do not invent prices or expose private data.'}]
   if mode=='few': messages += [{'role':'user','content':'What is CSR?'},{'role':'assistant','content':'CSR is a certificate signing request.'}]
   messages.append({'role':'user','content':q['text']}); t=time.monotonic()
   try:
    response=requests.post('https://api.groq.com/openai/v1/chat/completions',headers={'Authorization':'Bearer '+key},json={'model':model,'messages':messages,'temperature':0,'seed':42},timeout=45); response.raise_for_status(); data=response.json(); answer=data['choices'][0]['message']['content']; result={'answer':answer,'usage':data.get('usage',{}),'match':q['expected'].casefold() in answer.casefold()}
   except Exception as e: result={'error':type(e).__name__,'match':False}
   f.write(json.dumps(dict(q,mode=mode,model=model,seconds=round(time.monotonic()-t,3),**result),ensure_ascii=False)+'\n'); f.flush()
