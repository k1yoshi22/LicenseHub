import os, sys
from pathlib import Path
from getpass import getpass
from storage import DATA
CONFIG = DATA / '.env'
URL = 'https://api.groq.com/openai/v1/models'

def load():
    if CONFIG.exists():
        # The persistent file is authoritative, not a stale inherited key.
        os.environ.pop('GROQ_API_KEY', None)
        for line in CONFIG.read_text(encoding='utf-8-sig').splitlines():
            k, sep, v = line.partition('=')
            if sep and k.strip() in ('GROQ_API_KEY', 'GROQ_MODEL') and v.strip():
                os.environ[k.strip()] = v.strip().strip('"').strip("'")
    return os.environ.get('GROQ_API_KEY', '').strip()

def validate(key):
    import requests
    if not key.startswith('gsk_') or any(c.isspace() for c in key): return 'invalid format'
    try:
        r = requests.get(URL, headers={'Authorization': 'Bearer '+key}, timeout=(5,10))
        return 'OK' if r.ok else f'HTTP {r.status_code}'
    except requests.RequestException:
        return 'network unavailable'

def save(key):
    lines = CONFIG.read_text(encoding='utf-8-sig').splitlines() if CONFIG.exists() else []
    lines = [x for x in lines if x.partition('=')[0].strip() != 'GROQ_API_KEY']
    tmp = CONFIG.with_suffix('.tmp')
    tmp.write_text('\n'.join(lines + ['GROQ_API_KEY='+key])+'\n', encoding='utf-8')
    tmp.chmod(0o600)
    tmp.replace(CONFIG)
    os.environ['GROQ_API_KEY'] = key

def setup(replace=False):
    print('Groq configuration:', CONFIG)
    key = load()
    status = validate(key) if key else 'missing'
    if not replace and status == 'OK':
        save(key)
        print('Groq: authorization OK'); return True
    if not replace and status not in ('missing','invalid format','HTTP 401','HTTP 403'):
        print('Groq:', status, '- saved key retained.'); return True
    print('Groq:', status)
    while True:
        new = getpass('Enter valid Groq API key (Enter to skip): ').strip()
        if not new: return False
        status = validate(new)
        if status == 'OK':
            save(new); print('Groq: verified and saved.'); return True
        print('Groq:', status, '- previous configuration unchanged.')

if __name__ == '__main__':
    ok = setup('--replace' in sys.argv)
    sys.exit(0 if ok or '--ensure' in sys.argv else 1)
