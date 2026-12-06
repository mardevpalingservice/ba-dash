#!/usr/bin/env python3
"""Daftarkan 'Desember 2026' ke data/access.enc (daftar bulan di dropdown).
Jalankan SEKALI di komputer Anda (password diketik di terminal, tidak disimpan/dikirim ke mana pun).
  pip install cryptography
  python add_month_2026-12.py  path/ke/data/access.enc
Default bulan tetap November 2026. File lama disimpan sebagai access.enc.bak."""
import sys,os,json,hashlib,getpass,shutil
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
ITER=600000
path=sys.argv[1] if len(sys.argv)>1 else 'data/access.enc'
u=open(path,'rb').read()
assert u[:4]==b'BAD2','Bukan file access.enc yang valid'
pw=getpass.getpass('Password dashboard: ')
salt=u[4:20]; key=hashlib.pbkdf2_hmac('sha256',pw.encode(),salt,ITER,32)
try: o=json.loads(AESGCM(key).decrypt(u[20:32],u[32:],b'BAD2'))
except Exception: sys.exit('Password salah / file rusak. Tidak ada yang diubah.')
if any(m['id']=='2026-12' for m in o['months']): sys.exit('2026-12 sudah terdaftar. Tidak ada yang diubah.')
o['months'].append({'id':'2026-12','label':'Desember 2026','file':'data/2026-12.enc'})
o['months'].sort(key=lambda m:m['id'])
o['defaultMonth']=o.get('defaultMonth') or '2026-11'   # default tidak diubah
iv=os.urandom(12); ct=AESGCM(key).encrypt(iv,json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),b'BAD2')
shutil.copyfile(path,path+'.bak'); open(path,'wb').write(b'BAD2'+salt+iv+ct)
print('OK. Bulan terdaftar:',[m['id'] for m in o['months']],'| default:',o['defaultMonth'])
