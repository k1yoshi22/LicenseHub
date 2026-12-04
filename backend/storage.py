import os, shutil, sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DATA=Path(os.environ.get('LICENSEHUB_DATA_DIR') or (Path(os.environ['LOCALAPPDATA'])/'LicenseHub' if os.environ.get('LOCALAPPDATA') else Path.home()/'.licensehub')).resolve()
DATA.mkdir(parents=True,exist_ok=True)
try: DATA.chmod(0o700)
except OSError: pass
legacy=ROOT/'instance'
if not (DATA/'licensehub.db').exists() and (legacy/'licensehub.db').exists():
    with sqlite3.connect(legacy/'licensehub.db') as src, sqlite3.connect(DATA/'licensehub.db') as dst: src.backup(dst)
if not (DATA/'secret').exists() and (legacy/'secret').exists(): shutil.copyfile(legacy/'secret',DATA/'secret')
if not (DATA/'.env').exists() and (ROOT/'.env').exists(): shutil.copyfile(ROOT/'.env',DATA/'.env')
