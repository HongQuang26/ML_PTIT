"""Create local Airflow credentials without printing or replacing them."""
import base64
import os
from pathlib import Path
import secrets

p = Path(__file__).with_name('.env')
values = {'AIRFLOW_UID':'50000','POSTGRES_PASSWORD':secrets.token_hex(18),
          'AIRFLOW_FERNET_KEY':base64.urlsafe_b64encode(os.urandom(32)).decode(),
          'AIRFLOW_WEBSERVER_SECRET':secrets.token_hex(32),'AIRFLOW_ADMIN_PASSWORD':secrets.token_urlsafe(24)}
try:
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
except FileExistsError:
    print('Existing .env kept unchanged.')
else:
    with os.fdopen(fd,'w') as f:
        f.write(''.join(f'{k}={v}\n' for k,v in values.items()))
    print('Created private .env.')
