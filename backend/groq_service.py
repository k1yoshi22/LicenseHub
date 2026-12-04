import os
from pathlib import Path
import requests

BASE='https://api.groq.com/openai/v1'
class GroqError(RuntimeError): pass

def generate(messages):
    from groq_config import load
    key=load()
    if not key: raise GroqError('GROQ_API_KEY missing')
    headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'}
    try:
        listing=requests.get(BASE+'/models',headers=headers,timeout=(10,20))
    except requests.RequestException as e:
        raise GroqError('Model discovery network: '+type(e).__name__) from None
    if not listing.ok:
        raise GroqError(f'Model discovery HTTP {listing.status_code}')
    try:
        available=[m['id'] for m in listing.json()['data'] if m.get('active',True) and isinstance(m.get('id'),str)]
    except (ValueError,KeyError,TypeError):
        raise GroqError('Invalid model list') from None
    excluded=('whisper','tts','speech','audio','guard','moderation','embedding','rerank','orpheus','compound')
    models=[m for m in available if not any(x in m.lower() for x in excluded)]
    preferred=os.environ.get('GROQ_MODEL','').strip()
    def rank(m):
        x=m.lower()
        return (0 if m==preferred else 1, 0 if 'instant' in x or '20b' in x or 'flash' in x else 1, 0 if any(t in x for t in ('llama','qwen','gpt-oss','kimi','gemma')) else 1, x)
    models=sorted(set(models),key=rank)
    if not models: raise GroqError('No available chat models in Groq account')
    errors=[]
    for model in models:
        try:
            r=requests.post(BASE+'/chat/completions',headers=headers,json={'model':model,'messages':messages,'temperature':0.3,'max_completion_tokens':2048},timeout=(10,35))
        except requests.RequestException as e:
            raise GroqError('Network: '+type(e).__name__) from None
        if not r.ok:
            try: code=r.json().get('error',{}).get('code') or r.json().get('error',{}).get('type') or ''
            except ValueError: code=''
            code=''.join(c for c in str(code) if c.isalnum() or c in '_-')[:80]
            errors.append(f'HTTP {r.status_code} {code} ({model})')
            if r.status_code in (401,403): break
            continue
        try: answer=r.json()['choices'][0]['message']['content']
        except (ValueError,KeyError,IndexError,TypeError):
            errors.append('Invalid response'); continue
        if isinstance(answer,str) and answer.strip(): return answer.strip()
        errors.append('Empty response')
    raise GroqError('; '.join(errors))

if __name__=='__main__':
    from groq_config import load
    load()
    try: print('Groq OK:',generate([{'role':'user','content':'Reply with OK'}]))
    except GroqError as e: print('Groq ERROR:',e); raise SystemExit(1)
