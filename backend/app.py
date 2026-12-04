import time, hmac
import os, sqlite3, ssl, socket, ipaddress, hashlib, secrets, json, re, io
from datetime import datetime, timezone, timedelta
from functools import wraps
from pathlib import Path
from urllib.parse import urlparse
from flask import g, Flask, request, redirect, url_for, session, flash, render_template, jsonify, send_file, abort
from werkzeug.security import generate_password_hash, check_password_hash
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, ec, padding
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives.serialization import pkcs7, pkcs12
from cryptography.hazmat.backends import default_backend

BASE=Path(__file__).resolve().parent
from groq_config import load as load_groq_config
load_groq_config()
from storage import DATA
app=Flask(__name__, template_folder=str(BASE.parent / "frontend" / "templates"), static_folder=str(BASE.parent / "frontend" / "static"))
app.secret_key=os.environ.get('LICENSEHUB_SECRET') or ((DATA/'secret').read_text() if (DATA/'secret').exists() else secrets.token_hex(32))
if not (DATA/'secret').exists(): (DATA/'secret').write_text(app.secret_key)
app.config.update(MAX_CONTENT_LENGTH=8*1024*1024,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax',PERMANENT_SESSION_LIFETIME=timedelta(days=3650))
DB=DATA/'licensehub.db'
PRODUCTS=['SSL/TLS','Code Signing','Document Signing','Private CA']
PLANS={'Free':0,'Professional':9990,'Enterprise':49990}
MIN_PLAN=dict(zip(PRODUCTS,['Free','Professional','Professional','Enterprise']))
def allowed(product):
 return product in MIN_PLAN and list(PLANS).index(current()['plan'])>=list(PLANS).index(MIN_PLAN[product])

def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c

def init():
 with db() as c:
  c.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,email TEXT UNIQUE NOT NULL,password TEXT NOT NULL,role TEXT NOT NULL DEFAULT 'client',plan TEXT NOT NULL DEFAULT 'Free',created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS domains(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),name TEXT NOT NULL,created TEXT, UNIQUE(user_id,name));
CREATE TABLE IF NOT EXISTS checks(id INTEGER PRIMARY KEY,user_id INTEGER REFERENCES users(id),domain TEXT,checked TEXT,result TEXT);
CREATE TABLE IF NOT EXISTS certificates(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),name TEXT,subject TEXT,issuer TEXT,serial TEXT,expires TEXT,pem TEXT,revoked INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS applications(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),product TEXT,domain TEXT,csr TEXT,status TEXT DEFAULT 'pending',expert_note TEXT,created TEXT);
CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),plan TEXT,amount INTEGER,status TEXT DEFAULT 'unpaid',created TEXT,paid TEXT);
CREATE TABLE IF NOT EXISTS monitor_checks(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),domain TEXT,checked TEXT,result TEXT);
CREATE TABLE IF NOT EXISTS file_checks(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),name TEXT,size INTEGER,sha256 TEXT,matched INTEGER,created TEXT);
CREATE TABLE IF NOT EXISTS chats(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),question TEXT,answer TEXT,source TEXT,created TEXT);
CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY,v TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS password_resets(email TEXT PRIMARY KEY, digest TEXT NOT NULL, expires INTEGER NOT NULL, requested INTEGER NOT NULL, attempts INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS reset_limits(bucket TEXT PRIMARY KEY, started INTEGER NOT NULL, count INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,actor INTEGER,action TEXT,created TEXT);
''')
  c.execute('CREATE TABLE IF NOT EXISTS recovery_codes(user_id INTEGER PRIMARY KEY REFERENCES users(id), digest TEXT NOT NULL)')
  if 'auth_version' not in [r[1] for r in c.execute('PRAGMA table_info(users)')]:c.execute('ALTER TABLE users ADD COLUMN auth_version INTEGER NOT NULL DEFAULT 0')
  if 'blocked' not in [r[1] for r in c.execute('PRAGMA table_info(users)')]:c.execute('ALTER TABLE users ADD COLUMN blocked INTEGER NOT NULL DEFAULT 0')
  if 'cancelled_at' not in [r[1] for r in c.execute('PRAGMA table_info(orders)')]:c.execute('ALTER TABLE orders ADD COLUMN cancelled_at TEXT')
  for table,col,typ in [('orders','expires','TEXT'),('orders','months','INTEGER DEFAULT 1')]:
   if col not in [r[1] for r in c.execute('PRAGMA table_info('+table+')')]:c.execute('ALTER TABLE '+table+' ADD COLUMN '+col+' '+typ)
  c.execute("UPDATE orders SET status=CASE WHEN paid IS NOT NULL THEN 'paid' ELSE 'unpaid' END WHERE status IS NULL OR status='None'")
  c.execute("UPDATE orders SET expires=strftime('%Y-%m-%dT%H:%M:%S+00:00',paid,'+1 month') WHERE status='paid' AND expires IS NULL")
  c.execute("UPDATE users SET role='client' WHERE role NOT IN ('admin','client')")
  for k,v in PLANS.items():
   c.execute('INSERT OR IGNORE INTO settings VALUES (?,?)',('price_'+k,str(v)))
   monthly=int(c.execute('SELECT v FROM settings WHERE k=?',('price_'+k,)).fetchone()[0])
   c.execute('INSERT OR IGNORE INTO settings VALUES (?,?)',('year_price_'+k,str(monthly*12)))
init()

def now():return datetime.now(timezone.utc).isoformat()
def current():
 if not session.get('uid'):return None
 if hasattr(g,'lh_user'):return g.lh_user
 with db() as c:
  c.execute("UPDATE users SET plan='Free' WHERE id=? AND role='client' AND plan!='Free' AND NOT EXISTS (SELECT 1 FROM orders WHERE user_id=users.id AND status='paid' AND cancelled_at IS NULL AND expires>?)",(session['uid'],now()))
  g.lh_user=c.execute('SELECT * FROM users WHERE id=? AND blocked=0',(session['uid'],)).fetchone()
  if g.lh_user and g.lh_user['auth_version']!=session.get('auth_version',0):
   session.pop('uid',None);g.lh_user=None
  return g.lh_user
def login_required(f):
 @wraps(f)
 def wrapper(*a,**kw):
  if not current():return redirect(url_for('login'))
  return f(*a,**kw)
 return wrapper

def roles(*allowed):
 def decorator(f):
  @wraps(f)
  def wrapper(*a,**kw):
   u=current()
   if not u:return redirect(url_for('login'))
   if u['role'] not in allowed:abort(403)
   return f(*a,**kw)
  return wrapper
 return decorator

@app.before_request
def csrf():
 if 'csrf' not in session:session['csrf']=secrets.token_hex(24)
 if request.method in ('POST','PUT','PATCH','DELETE') and request.endpoint not in ('static',):
  if request.form.get('csrf')!=session['csrf'] and request.headers.get('X-CSRF-Token')!=session['csrf']:
   if request.endpoint=='logout':return redirect(url_for('logout_confirm'))
   abort(400,'CSRF token missing')

@app.context_processor
def ctx():
 with db() as c: prices={p:int(c.execute('SELECT v FROM settings WHERE k=?',('price_'+p,)).fetchone()[0]) for p in PLANS}
 with db() as c: yearly={p:int(c.execute('SELECT v FROM settings WHERE k=?',('year_price_'+p,)).fetchone()[0]) for p in PLANS}
 u=current()
 with db() as c: recovery_ready=bool(u and c.execute('SELECT 1 FROM recovery_codes WHERE user_id=?',(u['id'],)).fetchone())
 return {'recovery_ready':recovery_ready,'me':u,'products':PRODUCTS,'plans':prices,'yearly':yearly,'csrf':session.get('csrf'),'minimum':MIN_PLAN}

@app.route('/')
def home():return render_template('home.html')
@app.route('/register',methods=['GET','POST'])
def register():
 if current():return redirect(url_for('admin' if current()['role']=='admin' else 'dashboard'))
 if request.method=='POST':
  email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
  if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',email) or len(password)<8:flash('Use a valid email and password of at least 8 characters','error')
  else:
   try:
    with db() as c:
     uid=c.execute('INSERT INTO users(email,password,created) VALUES (?,?,?)',(email,generate_password_hash(password),now())).lastrowid
     code=new_recovery_code(c,uid)
    session.clear();session['uid']=uid;session['csrf']=secrets.token_hex(24);session.permanent=request.form.get('remember')=='1'
    return recovery_page('recovery_code.html',code=code,registered=True)
   except sqlite3.IntegrityError:flash('Email already registered','error')
 return render_template('auth.html',mode='register')
@app.route('/login',methods=['GET','POST'])
def login():
 if current():return redirect(url_for('admin' if current()['role']=='admin' else 'dashboard'))
 if request.method=='POST':
  with db() as c:u=c.execute('SELECT * FROM users WHERE email=?',(request.form.get('email','').strip().lower(),)).fetchone()
  if u and not u['blocked'] and check_password_hash(u['password'],request.form.get('password','')):
   session.clear();session['uid']=u['id'];session['auth_version']=u['auth_version'];session['csrf']=secrets.token_hex(24);session.permanent=request.form.get('remember')=='1';return redirect(url_for('admin' if u['role'] in ('admin',) else 'dashboard'))
  flash('Incorrect credentials','error')
 return render_template('auth.html',mode='login')
def new_recovery_code(c, uid):
 code=secrets.token_hex(16).upper()
 c.execute('INSERT OR REPLACE INTO recovery_codes VALUES (?,?)',(uid,hashlib.sha256(code.encode()).hexdigest()))
 return '-'.join(code[i:i+4] for i in range(0,len(code),4))

def recovery_page(template, **kwargs):
 return render_template(template, **kwargs),200,{'Cache-Control':'no-store','Referrer-Policy':'no-referrer'}

@app.route('/recovery-code',methods=['GET','POST'])
@login_required
def recovery_settings():
 u=current()
 if request.method=='POST':
  with db() as c:
   c.execute('BEGIN IMMEDIATE')
   fresh=c.execute('SELECT * FROM users WHERE id=? AND blocked=0',(u['id'],)).fetchone()
   if fresh and fresh['auth_version']==session.get('auth_version',0) and check_password_hash(fresh['password'],request.form.get('password','')):
    code=new_recovery_code(c,u['id'])
    return recovery_page('recovery_code.html',code=code)
  flash('Incorrect credentials','error')
 return recovery_page('recovery_code.html')

@app.route('/change-password',methods=['GET','POST'])
@login_required
def change_password():
 u=current()
 if request.method=='POST':
  password=request.form.get('password','')
  if not 8<=len(password)<=128 or password!=request.form.get('confirm'):
   flash('Passwords must match and contain 8 to 128 characters.','error')
  else:
   with db() as c:
    c.execute('BEGIN IMMEDIATE')
    fresh=c.execute('SELECT * FROM users WHERE id=? AND blocked=0',(u['id'],)).fetchone()
    if fresh and fresh['auth_version']==session.get('auth_version',0) and check_password_hash(fresh['password'],request.form.get('current_password','')):
     c.execute('UPDATE users SET password=?,auth_version=auth_version+1 WHERE id=?',(generate_password_hash(password),u['id']))
     session.clear();flash('Password updated. Sign in again.','success');return redirect(url_for('login'))
   flash('Incorrect credentials','error')
 return recovery_page('change_password.html')

@app.route('/reset-password',methods=['GET','POST'])
@app.route('/forgot-password',methods=['GET','POST'])
def forgot_password():
 if current():return redirect(url_for('recovery_settings'))
 if request.method=='POST':
  email=request.form.get('email','').strip().lower(); code=request.form.get('code','').replace('-','').replace(' ','').upper(); password=request.form.get('password',''); confirm=request.form.get('confirm','')
  if not 8<=len(password)<=128 or password!=confirm:
   flash('Passwords must match and contain 8 to 128 characters.','error')
  else:
   stamp=int(time.time()); bucket='backup:'+hashlib.sha256(email.encode()).hexdigest()
   with db() as c:
    c.execute('BEGIN IMMEDIATE')
    c.execute('DELETE FROM reset_limits WHERE started<?',(stamp-900,))
    limit=c.execute('SELECT count FROM reset_limits WHERE bucket=?',(bucket,)).fetchone()
    if not limit or limit[0]<5:
     c.execute('INSERT INTO reset_limits VALUES (?,?,1) ON CONFLICT(bucket) DO UPDATE SET count=count+1',(bucket,stamp))
     row=c.execute('SELECT u.id,r.digest FROM users u JOIN recovery_codes r ON r.user_id=u.id WHERE u.email=? AND u.blocked=0',(email,)).fetchone()
     if row and re.fullmatch(r'[A-F0-9]{32}',code) and hmac.compare_digest(row['digest'],hashlib.sha256(code.encode()).hexdigest()):
      c.execute('UPDATE users SET password=?,auth_version=auth_version+1 WHERE id=?',(generate_password_hash(password),row['id']))
      replacement=new_recovery_code(c,row['id']); c.execute('DELETE FROM reset_limits WHERE bucket=?',(bucket,))
      session.clear();return recovery_page('recovery_code.html',code=replacement,reset=True)
     flash('Invalid email or recovery code.','error')
    else:flash('Too many attempts. Try again in 15 minutes.','error')
 return recovery_page('reset.html')

@app.get('/logout')
def logout_confirm():return render_template('logout.html'),200,{'Cache-Control':'no-store'}
@app.post('/logout')
def logout():session.clear();return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
 u=current()
 if u['role'] in ('admin',):return redirect(url_for('admin'))
 with db() as c:
  certs=c.execute('SELECT * FROM certificates WHERE user_id=? ORDER BY id DESC',(u['id'],)).fetchall()
  checks=c.execute('SELECT * FROM checks WHERE user_id=? ORDER BY id DESC LIMIT 10',(u['id'],)).fetchall()
  apps=c.execute('SELECT * FROM applications WHERE user_id=? ORDER BY id DESC',(u['id'],)).fetchall()
  orders=c.execute('SELECT * FROM orders WHERE user_id=? ORDER BY id DESC',(u['id'],)).fetchall()
  domains=c.execute('SELECT * FROM domains WHERE user_id=? ORDER BY id DESC',(u['id'],)).fetchall()
  history=c.execute('SELECT * FROM monitor_checks WHERE user_id=? ORDER BY id DESC LIMIT 100',(u['id'],)).fetchall()
  monitored=[]
  for d in domains:
   last=c.execute('SELECT * FROM monitor_checks WHERE user_id=? AND domain=? ORDER BY id DESC LIMIT 1',(u['id'],d['name'])).fetchone()
   r=json.loads(last['result']) if last else {}
   monitored.append((d['name'],r,last['checked'] if last else ''))
 return render_template('dashboard.html',certs=certs,checks=checks,apps=apps,orders=orders,monitored=monitored,monitor_history=history)

@app.route('/catalog')
def catalog():return render_template('catalog.html')

def safe_host(host):
 host=host.strip()
 if not host or len(host)>2048 or any(ord(c)<33 for c in host):raise ValueError('Enter a valid public domain, IP or HTTPS URL')
 if '://' in host:
  parsed=urlparse(host)
  if parsed.scheme.lower() not in ('https','http') or parsed.username is not None or parsed.password is not None or parsed.port not in (None,443) or not parsed.hostname:raise ValueError('Only public HTTP or HTTPS URLs on port 443 are supported')
  host=parsed.hostname
 elif host.startswith('[') and host.endswith(']'):host=host[1:-1]
 host=host.rstrip('.').lower()
 if '%' in host:raise ValueError('Non-public address blocked')
 try: literal=ipaddress.ip_address(host)
 except ValueError:literal=None
 if literal is not None:
  ips={str(literal)};host=str(literal)
 else:
  try:host=host.encode('idna').decode('ascii')
  except UnicodeError:raise ValueError('Enter a valid public domain, IP or HTTPS URL')
  if not re.fullmatch(r'(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]{1,62}',host):raise ValueError('Enter a valid public domain, IP or HTTPS URL')
  try:infos=socket.getaddrinfo(host,443,type=socket.SOCK_STREAM)
  except socket.gaierror:raise ValueError('Domain could not be resolved')
  ips={str(ipaddress.ip_address(x[4][0])) for x in infos}
 for address in ips:
  ip=ipaddress.ip_address(address)
  if not ip.is_global or ip.is_multicast or ip.is_reserved or getattr(ip,'ipv4_mapped',None) or getattr(ip,'sixtofour',None) or getattr(ip,'teredo',None) or (ip.version==6 and ip in ipaddress.ip_network('64:ff9b::/96')):raise ValueError('Non-public address blocked')
 if not ips:raise ValueError('No public IP addresses')
 return host,ips

def tls_check(host):
 host,ips=safe_host(host)
 # Connect only to a previously vetted IP; do not resolve again during connection.
 ip=None;raw=None
 for candidate in sorted(ips,key=lambda x:(ipaddress.ip_address(x).version,x))[:4]:
  try:raw=socket.create_connection((candidate,443),timeout=5);ip=candidate;break
  except OSError:continue
 if raw is None:raise ValueError('Could not connect to public server on port 443')
 try:
  with ssl._create_unverified_context().wrap_socket(raw,server_hostname=host) as s:
   s.settimeout(5);der=s.getpeercert(binary_form=True);version=s.version();cipher=s.cipher()[0]
  cert=x509.load_der_x509_certificate(der)
  try:
   san=cert.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
   sans=san.get_values_for_type(x509.DNSName)+[str(x) for x in san.get_values_for_type(x509.IPAddress)]
  except x509.ExtensionNotFound:sans=[]
  remaining=(cert.not_valid_after_utc-datetime.now(timezone.utc)).days
  try:
   # Certificate validation including hostname and trust, using pinned IP.
   raw2=socket.create_connection((ip,443),timeout=5)
   with ssl.create_default_context().wrap_socket(raw2,server_hostname=host) as verified:verified.settimeout(5);verified.do_handshake()
   trusted=True;trust_error=''
  except Exception as e:trusted=False;trust_error=str(e)[:200]
  pub=cert.public_key();size=getattr(pub,'key_size',None)
  result={'domain':host,'ip_address':ip,'subject':cert.subject.rfc4514_string(),'issuer':cert.issuer.rfc4514_string(),'cn':', '.join(a.value for a in cert.subject.get_attributes_for_oid(NameOID.COMMON_NAME)),'sans':sans,'serial':hex(cert.serial_number),'from':cert.not_valid_before_utc.isoformat(),'expires':cert.not_valid_after_utc.isoformat(),'days':remaining,'fingerprint':cert.fingerprint(hashes.SHA256()).hex(':').upper(),'signature':cert.signature_algorithm_oid._name,'public_key':type(pub).__name__+' '+str(size or ''),'tls':version,'cipher':cipher,'trusted':trusted,'trust_error':trust_error,'status':'valid' if trusted and remaining>=0 else 'warning'}
  return result
 finally:raw.close()

@app.route('/tls',methods=['GET','POST'])
def tls():
 result=None;error=None;host=''
 if request.method=='POST':
  host=request.form.get('domain','')
  try:
   result=tls_check(host)
   if current():
    with db() as c:c.execute('INSERT INTO checks(user_id,domain,checked,result) VALUES (?,?,?,?)',(current()['id'],host,now(),json.dumps(result)))
  except ValueError as e:error=str(e)[:250]
  except ssl.SSLError:error='TLS handshake failed'
  except OSError:error='Could not connect to public server on port 443'
 return render_template('tls.html',result=result,error=error,host=host)

@app.route('/csr',methods=['GET','POST'])
@roles('client')
def csr():
 if current()['plan']=='Free':return redirect(url_for('plan'))
 product=request.values.get('product','SSL/TLS')
 if not allowed(product):return redirect(url_for('plan'))
 output=None;error=None
 if request.method=='POST':
  try:
   name=request.form.get('cn','').strip()
   if product=='SSL/TLS':name=name.rstrip('.').lower().encode('idna').decode()
   elif not 1<=len(name)<=64:raise ValueError('Invalid subject name')
   if product=='SSL/TLS' and not re.fullmatch(r'(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}',name):raise ValueError('Invalid DNS name')
   password=request.form.get('passphrase','')
   if len(password)<12:raise ValueError('Passphrase must contain at least 12 characters')
   algorithm=request.form.get('algorithm','RSA')
   if algorithm not in ('RSA','ECC'):abort(400)
   key=rsa.generate_private_key(public_exponent=65537,key_size=3072) if algorithm=='RSA' else ec.generate_private_key(ec.SECP256R1())
   attrs=[x509.NameAttribute(NameOID.COMMON_NAME,name)]
   for field,oid in [('organization',NameOID.ORGANIZATION_NAME),('country',NameOID.COUNTRY_NAME),('city',NameOID.LOCALITY_NAME),('region',NameOID.STATE_OR_PROVINCE_NAME)]:
    value=request.form.get(field,'').strip()
    if value:
     if field=='country' and not re.fullmatch('[A-Z]{2}',value):raise ValueError('Use a two-letter country code')
     attrs.append(x509.NameAttribute(oid,value))
   subject=x509.Name(attrs)
   builder=x509.CertificateSigningRequestBuilder().subject_name(subject)
   if product=='SSL/TLS':builder=builder.add_extension(x509.SubjectAlternativeName([x509.DNSName(name)]),critical=False)
   req=builder.sign(key,hashes.SHA256())
   output={'csr':req.public_bytes(serialization.Encoding.PEM).decode(),'key':key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.BestAvailableEncryption(request.form['passphrase'].encode())).decode()}
  except Exception as e:error=str(e)
 return render_template('csr.html',output=output,error=error,product=product),200,{'Cache-Control':'no-store'}

@app.route('/certificates/import',methods=['POST'])
@roles('client')
def import_cert():
 f=request.files.get('certificate')
 if not f:abort(400)
 raw=f.read(512*1024+1)
 try:
  if len(raw)>512*1024:raise ValueError('File too large')
  ext=Path(f.filename).suffix.lower()
  if ext in ('.pfx','.p12'):
   _,cert,chain=pkcs12.load_key_and_certificates(raw,request.form.get('cert_password','').encode() or None);certs=([cert] if cert else [])+list(chain or [])
  elif ext=='.p7b':certs=pkcs7.load_pem_pkcs7_certificates(raw) if b'-----BEGIN' in raw else pkcs7.load_der_pkcs7_certificates(raw)
  elif b'-----BEGIN CERTIFICATE-----' in raw:certs=x509.load_pem_x509_certificates(raw)
  else:certs=[x509.load_der_x509_certificate(raw)]
  if not certs:raise ValueError('No certificates found')
  with db() as c:
   for cert in certs:
    pem=cert.public_bytes(serialization.Encoding.PEM).decode()
    c.execute('INSERT INTO certificates(user_id,name,subject,issuer,serial,expires,pem) VALUES (?,?,?,?,?,?,?)',(current()['id'],f.filename[:120],cert.subject.rfc4514_string(),cert.issuer.rfc4514_string(),hex(cert.serial_number),cert.not_valid_after_utc.isoformat(),pem))
  flash('Certificate imported','success')
 except Exception as e:flash('Invalid certificate: '+str(e)[:100],'error')
 return redirect(url_for('dashboard'))
@app.get('/certificates/<int:cid>/download')
@roles('client')
def download_cert(cid):
 with db() as c:r=c.execute('SELECT pem FROM certificates WHERE id=? AND user_id=?',(cid,current()['id'])).fetchone()
 if not r:abort(404)
 return send_file(io.BytesIO(r['pem'].encode()),as_attachment=True,download_name='certificate.crt',mimetype='application/x-pem-file')

def cert_info(row):
 cert=x509.load_pem_x509_certificate(row['pem'].encode())
 fp=cert.fingerprint(hashes.SHA256()).hex()
 status='Revoked' if row['revoked'] else 'Expired' if cert.not_valid_after_utc<datetime.now(timezone.utc) else 'Not yet valid' if cert.not_valid_before_utc>datetime.now(timezone.utc) else 'Within validity period'
 return cert,fp,status
@app.get('/verify-certificate/<fingerprint>')
def verify_certificate(fingerprint):
 if not re.fullmatch('[a-f0-9]{64}',fingerprint):abort(404)
 with db() as c:rows=c.execute('SELECT * FROM certificates').fetchall()
 for row in rows:
  cert,fp,status=cert_info(row)
  if fp==fingerprint:return render_template('verify_certificate.html',cert=cert,fp=fp,status=status)
 abort(404)
@app.get('/certificates/<int:cid>/pdf')
@roles('client')
def certificate_pdf(cid):
 from certificate_pdf import make_pdf
 with db() as c:row=c.execute('SELECT * FROM certificates WHERE id=? AND user_id=?',(cid,current()['id'])).fetchone()
 if not row:abort(404)
 cert,fp,status=cert_info(row)
 base=os.environ.get('LICENSEHUB_PUBLIC_URL','').rstrip('/')
 if not base:
  host=request.host.split(':')[0]
  base='https://'+host if re.fullmatch(r'[a-z0-9-]+\.trycloudflare\.com',host) else 'http://127.0.0.1:5050'
 return send_file(make_pdf(cert,fp,status,base+'/verify-certificate/'+fp),as_attachment=True,download_name='certificate.pdf',mimetype='application/pdf')
@app.route('/applications',methods=['GET','POST'])
@roles('client')
def applications():
 product=request.values.get('product','SSL/TLS')
 if product not in PRODUCTS:abort(400)
 if not allowed(product):
  if request.method=='POST':abort(403)
  return redirect(url_for('plan'))
 if request.method=='POST':
  domain=request.form.get('domain','').strip(); raw=request.form.get('csr','').strip()
  try:
   if not domain or len(domain)>253 or len(raw)>12000:raise ValueError()
   req=x509.load_pem_x509_csr(raw.encode())
   if not req.is_signature_valid:raise ValueError()
  except Exception:
   flash('Valid CSR required','error');return render_template('application.html',product=product),400
  with db() as c:c.execute('INSERT INTO applications(user_id,product,domain,csr,created) VALUES (?,?,?,?,?)',(current()['id'],product,domain,raw,now()))
  flash('Application submitted','success');return redirect(url_for('dashboard',_anchor='applications'))
 return render_template('application.html',product=product)

@app.route('/plans',methods=['GET','POST'])
@roles('client')
def plan():
 if request.method=='POST':
  p=request.form.get('plan')
  if p not in PLANS:abort(400)
  with db() as c:
   amount=0 if p=='Free' else int(c.execute('SELECT v FROM settings WHERE k=?',('price_'+p,)).fetchone()[0])
   uid=current()['id']
   months=12 if request.form.get('months')=='12' else 1
   if months==12: amount=0 if p=='Free' else int(c.execute('SELECT v FROM settings WHERE k=?',('year_price_'+p,)).fetchone()[0])
   if p=='Free':
    c.execute('UPDATE users SET plan=? WHERE id=?',(p,uid))
    c.execute("UPDATE orders SET cancelled_at=? WHERE user_id=? AND status='paid' AND cancelled_at IS NULL",(now(),uid))
    return redirect(url_for('dashboard',_anchor='subscriptions'))
   oid=c.execute('INSERT INTO orders(user_id,plan,amount,created,status,months) VALUES (?,?,?,?,?,?)',(uid,p,amount,now(),'unpaid',months)).lastrowid
  return redirect(url_for('pay',oid=oid))
 return render_template('plans.html')
@app.route('/orders/<int:oid>/pay',methods=['GET','POST'])
@roles('client')
def pay(oid):
 with db() as c:
  order=c.execute('SELECT * FROM orders WHERE id=? AND user_id=?',(oid,current()['id'])).fetchone()
  if not order:abort(404)
  if order['status']=='paid':return redirect(url_for('receipt',oid=oid))
  if order['status']!='unpaid':abort(409)
  if datetime.fromisoformat(order['created'])<datetime.now(timezone.utc)-timedelta(hours=3):
   c.execute('UPDATE orders SET status=? WHERE id=?',('cancelled',oid));flash('Order expired','error');return redirect(url_for('dashboard'))
  if request.method=='POST':
   brand=request.form.get('brand','')
   if order['amount'] and brand not in ('Visa','Mastercard','Demo'):abort(400)
   c.execute('CREATE TABLE IF NOT EXISTS payment_demo(order_id INTEGER PRIMARY KEY,brand TEXT)')
   updated=c.execute('UPDATE orders SET status=?,paid=?,expires=? WHERE id=? AND status=?',('paid',now(),(datetime.now(timezone.utc)+timedelta(days=365 if order['months']==12 else 30)).isoformat(),oid,'unpaid'))
   if updated.rowcount:
    c.execute('INSERT INTO payment_demo VALUES (?,?)',(oid,brand if order['amount'] else 'Free'))
    c.execute("UPDATE orders SET cancelled_at=? WHERE user_id=? AND id!=? AND status='paid' AND cancelled_at IS NULL",(now(),current()['id'],oid))
    c.execute('UPDATE users SET plan=? WHERE id=?',(order['plan'],current()['id']))
   return redirect(url_for('receipt',oid=oid))
 return render_template('checkout.html',order=order)

@app.get('/orders/<int:oid>/receipt')
@roles('client','admin')
def receipt(oid):
 with db() as c:
  c.execute('CREATE TABLE IF NOT EXISTS payment_demo(order_id INTEGER PRIMARY KEY,brand TEXT)')
  order=c.execute('SELECT orders.*,users.email,payment_demo.brand FROM orders JOIN users ON users.id=orders.user_id LEFT JOIN payment_demo ON payment_demo.order_id=orders.id WHERE orders.id=? AND orders.status=?',(oid,'paid')).fetchone()
 if not order or (current()['role']!='admin' and order['user_id']!=current()['id']):abort(404)
 if request.args.get('pdf')=='1':
  from receipt_pdf import make_receipt
  return send_file(make_receipt(order,request.args.get('lang','ru')),mimetype='application/pdf',as_attachment=True,download_name=f'receipt-{oid}.pdf',max_age=0)
 return render_template('receipt.html',order=order),200,{'Cache-Control':'no-store'}

@app.route('/admin')
@roles('admin',)
def admin():
 with db() as c:
  apps=c.execute('SELECT a.*,u.email FROM applications a JOIN users u ON u.id=a.user_id ORDER BY a.id DESC').fetchall()
  users=c.execute('SELECT id,email,role,plan,created,blocked,(SELECT COUNT(*) FROM applications WHERE user_id=users.id) AS app_count,(SELECT COUNT(*) FROM certificates WHERE user_id=users.id) AS cert_count FROM users WHERE role="client" ORDER BY id').fetchall() if current()['role']=='admin' else []
  orders=c.execute('SELECT o.*,u.email FROM orders o JOIN users u ON u.id=o.user_id ORDER BY o.id DESC').fetchall() if current()['role']=='admin' else []
  certs=c.execute('SELECT c.*,u.email FROM certificates c JOIN users u ON u.id=c.user_id ORDER BY c.id DESC').fetchall()
  counts={t:c.execute('SELECT COUNT(*) FROM '+t).fetchone()[0] for t in ('certificates','applications','checks')};counts={'Clients':len(users),**counts}
  audit=c.execute('SELECT a.*,u.email FROM audit a LEFT JOIN users u ON u.id=a.actor ORDER BY a.id DESC LIMIT 200').fetchall()
 return render_template('admin.html',apps=apps,users=users,orders=orders,certs=certs,counts=counts,audit=audit)
@app.post('/admin/prices')
@roles('admin')
def prices():
 try:
  values={prefix+p:int(request.form[prefix+p]) for prefix in ('price_','year_price_') for p in PLANS}
  if any(v<0 or v>100000000 for v in values.values()):raise ValueError()
 except (ValueError,KeyError):abort(400)
 with db() as c:
  values['price_Free']=values['year_price_Free']=0
  for p,v in values.items():c.execute('UPDATE settings SET v=? WHERE k=?',(str(v),p))
 return redirect(url_for('admin',_anchor='prices'))
@app.post('/admin/applications/<int:aid>')
@roles('admin',)
def decide(aid):
 status=request.form.get('status')
 if status not in ('approved','rejected','needs_info'):abort(400)
 with db() as c:c.execute('UPDATE applications SET status=?,expert_note=? WHERE id=?',(status,request.form.get('note','')[:1000],aid));c.execute('INSERT INTO audit(actor,action,created) VALUES (?,?,?)',(current()['id'],'application '+str(aid)+' '+status,now()))
 return redirect(url_for('admin',_anchor='applications'))
@app.post('/admin/users/<int:uid>/block')
@roles('admin')
def block_client(uid):
 value=request.form.get('blocked')
 if value not in ('0','1'):abort(400)
 with db() as c:
  if not c.execute("UPDATE users SET blocked=? WHERE id=? AND role='client'",(int(value),uid)).rowcount:abort(404)
  c.execute('INSERT INTO audit(actor,action,created) VALUES (?,?,?)',(current()['id'],'client '+str(uid)+' blocked='+value,now()))
 return redirect(url_for('admin',_anchor='users'))

@app.post('/orders/<int:oid>/cancel')
@roles('client')
def cancel_order(oid):
 uid=current()['id']
 with db() as c:
  o=c.execute('SELECT * FROM orders WHERE id=? AND user_id=?',(oid,uid)).fetchone()
  if not o:abort(404)
  if o['status'] in ('unpaid','cancelled'):c.execute('DELETE FROM orders WHERE id=?',(oid,))
  elif o['status']=='paid' and not o['cancelled_at']:
   c.execute('UPDATE orders SET cancelled_at=? WHERE id=?',(now(),oid))
   c.execute("UPDATE users SET plan='Free' WHERE id=? AND NOT EXISTS (SELECT 1 FROM orders WHERE user_id=? AND status='paid' AND cancelled_at IS NULL AND expires>?)",(uid,uid,now()))
 return redirect(url_for('dashboard',_anchor='subscriptions'))

@app.route('/verify-file')
def verify_file():return redirect(url_for('certificate_inspector'))

@app.route('/certificate-inspector',methods=['GET','POST'])
def certificate_inspector():
 result=None;error=None
 if request.method=='POST':
  try:
   data=request.files['certificate'].read(262145)
   if len(data)>262144 or b'PRIVATE KEY' in data:raise ValueError()
   cert=x509.load_pem_x509_certificate(data) if b'BEGIN CERTIFICATE' in data else x509.load_der_x509_certificate(data)
   from cryptography.hazmat.primitives.asymmetric import rsa,ec
   key=cert.public_key();today=datetime.now(timezone.utc)
   self_signed=False
   try:cert.verify_directly_issued_by(cert);self_signed=True
   except Exception:pass
   result={'Subject':cert.subject.rfc4514_string(),'Issuer':cert.issuer.rfc4514_string(),'Valid from':cert.not_valid_before_utc.isoformat(),'Expires':cert.not_valid_after_utc.isoformat(),'Status':'Expired' if today>cert.not_valid_after_utc else 'Not yet valid' if today<cert.not_valid_before_utc else 'Within validity period','Public key':('RSA' if isinstance(key,rsa.RSAPublicKey) else 'EC' if isinstance(key,ec.EllipticCurvePublicKey) else type(key).__name__)+' '+str(getattr(key,'key_size','')),'Self-signed':'Yes' if self_signed else 'No','Trust':'Not verified — issuer chain required'}
  except Exception:error='Invalid certificate. Upload a public CRT, CER or PEM file only (max 256 KB).'
 return render_template('file.html',result=result,error=error)

@app.route('/monitor',methods=['POST'])
@roles('client')
def monitor():
 uid=current()['id'];action=request.form.get('action');host=request.form.get('domain','')
 if action=='remove':
  with db() as c:c.execute('DELETE FROM domains WHERE user_id=? AND name=?',(uid,host))
 elif action=='add':
  try:host,_=safe_host(host)
  except Exception:flash('Invalid public domain or IP');return redirect('/dashboard#monitoring')
  with db() as c:
   if c.execute('SELECT COUNT(*) FROM domains WHERE user_id=?',(uid,)).fetchone()[0]<50:c.execute('INSERT OR IGNORE INTO domains(user_id,name,created) VALUES (?,?,?)',(uid,host,now()))
 elif action=='check':
  with db() as c:exists=c.execute('SELECT 1 FROM domains WHERE user_id=? AND name=?',(uid,host)).fetchone()
  if exists:monitor_check(uid,host)
 return redirect('/dashboard#monitoring')

def monitor_check(uid,host):
 try:r=tls_check(host)
 except Exception:r={'error':'Connection or TLS check failed'}
 with db() as c:c.execute('INSERT INTO monitor_checks(user_id,domain,checked,result) VALUES (?,?,?,?)',(uid,host,now(),json.dumps(r)))

def monitor_worker():
 import time
 while True:
  try:
   with db() as c:rows=c.execute("SELECT d.user_id,d.name FROM domains d JOIN users u ON u.id=d.user_id WHERE u.blocked=0 AND u.role='client' AND u.plan IN ('Professional','Enterprise') AND EXISTS (SELECT 1 FROM orders o WHERE o.user_id=u.id AND o.status='paid' AND o.cancelled_at IS NULL AND o.expires>?) AND NOT EXISTS (SELECT 1 FROM monitor_checks m WHERE m.user_id=d.user_id AND m.domain=d.name AND m.checked>?)",(now(),(datetime.now(timezone.utc)-timedelta(hours=6)).isoformat())).fetchall()
   for row in rows:monitor_check(row['user_id'],row['name'])
  except Exception:app.logger.exception('Monitoring cycle failed')
  time.sleep(60)

@app.route('/assistant',methods=['GET','POST'])
@login_required
def assistant():
 u=current(); uid=u['id']
 if request.method=='GET':
  with db() as c: rows=c.execute('SELECT question,answer,source FROM chats WHERE user_id=? ORDER BY id DESC LIMIT 30',(uid,)).fetchall()
  return jsonify(history=[dict(r) for r in reversed(rows)])
 if request.form.get('action')=='clear':
  with db() as c:c.execute('DELETE FROM chats WHERE user_id=?',(uid,))
  return jsonify(ok=True)
 q=request.form.get('question','').strip()[:1500]
 lang=request.form.get('lang','ru'); language={'ru':'Russian','kk':'Kazakh','en':'English'}.get(lang,'Russian')
 if not q:return jsonify(error='empty'),400
 from weather_service import weather_answer
 weather=weather_answer(q,lang) if re.search(r"погод|weather|forecast|ауа\s*рай|күн рай",q,re.I) else None
 if weather is not None:
  with db() as c:c.execute('INSERT INTO chats(user_id,question,answer,source,created) VALUES (?,?,?,?,?)',(uid,q,weather,'Open-Meteo',now()))
  return jsonify(answer=weather,source='Open-Meteo')
 if not load_groq_config():return jsonify(error='key'),503
 with db() as c:
  scope='' if u['role']=='admin' else ' WHERE user_id=?'
  args=() if u['role']=='admin' else (uid,)
  metrics={t:c.execute('SELECT COUNT(*) FROM '+t+scope,args).fetchone()[0] for t in ('certificates','applications','orders','checks','monitor_checks')}
  rows=c.execute('SELECT question,answer FROM chats WHERE user_id=? ORDER BY id DESC LIMIT 6',(uid,)).fetchall()
 from project_guide import guide
 with db() as c:
  live_prices={p:int(c.execute('SELECT v FROM settings WHERE k=?',('price_'+p,)).fetchone()[0]) for p in PLANS}
  live_yearly={p:int(c.execute('SELECT v FROM settings WHERE k=?',('year_price_'+p,)).fetchone()[0]) for p in PLANS}
 messages=[{'role':'system','content':f'You are LicenseHub security assistant. Reply in the language of the latest user message (Kazakh, Russian, or English), regardless of interface language or previous replies. Honor explicit requests to switch language. Recognize informal Kazakh written without Kazakh-specific letters, e.g. «казакша жауап бере аласынба» means reply in Kazakh. For ambiguous short messages use conversation context, then interface language ({language}). Never claim you only speak one language. Reply concisely, without internal reasoning. LicenseHub manages TLS checks, SHA-256 file checks, certificate imports, CSR, applications and subscriptions. User role is {u["role"]}. Authorized aggregate statistics: {metrics}. Scope: {"whole system" if u["role"]=="admin" else "own account"}. Plan {u["plan"]}. Never invent data or claim public issuance. No access to other accounts. Current monthly prices in KZT: {live_prices}. Current annual prices in KZT: {live_yearly}. {guide(u["role"])}'}]
 for row in reversed(rows):messages.extend([{'role':'user','content':row['question']},{'role':'assistant','content':row['answer']}])
 messages.append({'role':'user','content':q})
 try:
  from groq_service import generate
  answer=generate(messages)
 except Exception as exc:
  app.logger.exception('Groq request failed')
  from groq_service import GroqError
  diagnostic=str(exc) if isinstance(exc,GroqError) else type(exc).__name__
  return jsonify(error='service',detail={'ru':'ИИ временно недоступен. Попробуйте ещё раз.','kk':'ЖИ уақытша қолжетімсіз. Қайта көріңіз.','en':'AI is temporarily unavailable. Please try again.'}.get(lang,'AI unavailable')+' [Groq: '+diagnostic+']'),503
 with db() as c:c.execute('INSERT INTO chats(user_id,question,answer,source,created) VALUES (?,?,?,?,?)',(uid,q,answer,'Groq',now()))
 return jsonify(answer=answer,source='Groq')

@app.get('/analytics')
@roles('admin')
def analytics():
 u=current();uid=u['id'];today=datetime.now(timezone.utc)
 with db() as c:
  scope='' if u['role']=='admin' else ' WHERE user_id=?'
  args=() if u['role']=='admin' else (uid,)
  certs=c.execute('SELECT expires,revoked FROM certificates'+scope,args).fetchall()
  pending=c.execute("SELECT COUNT(*) FROM applications WHERE status='pending'"+('' if u['role']=='admin' else ' AND user_id=?'),args).fetchone()[0]
 active=soon=expired=0
 for cert in certs:
  if cert['revoked']:continue
  expiry=datetime.fromisoformat(cert['expires'])
  if expiry.tzinfo is None:expiry=expiry.replace(tzinfo=timezone.utc)
  if expiry<=today:expired+=1
  else:
   active+=1
   if expiry<=today+timedelta(days=3650):soon+=1
 stats={'Certificates':len(certs),'Active':active,'Expiring soon':soon,'Expired':expired,'Pending applications':pending}
 recommendation='No certificates to assess.' if not certs else 'Review expiring certificates and renew them before expiry.' if soon or expired else 'No expiry issues found in imported certificates.'
 return render_template('analytics.html',stats=stats,recommendation=recommendation)



@app.route('/health')
def health():return jsonify(status='ok',service='LicenseHub',build='emerald-auth-2')
if __name__=='__main__':
 print('LicenseHub Emerald Auth 2 | SQLite:', DB, flush=True)
 import threading
 threading.Thread(target=monitor_worker,daemon=True).start()
 app.run(host='127.0.0.1',port=5050,debug=False)
