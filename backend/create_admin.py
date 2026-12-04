import getpass
from app import db, now
from werkzeug.security import generate_password_hash
email=input('Admin email: ').strip().lower()
password=getpass.getpass('Admin password (min 12 chars): ')
if len(password)<12:raise SystemExit('Password too short')
with db() as c:
 c.execute('INSERT INTO users(email,password,role,created) VALUES (?,?,?,?) ON CONFLICT(email) DO UPDATE SET password=excluded.password,role=excluded.role',(email,generate_password_hash(password),'admin',now()))
print('Admin ready. Keep credentials private.')
