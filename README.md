# CIMS starter (synthetic training data only)
This is a partial lab prototype, not the complete ten-finding application. Do not expose to the internet. Use a disposable isolated VM. No real records.

Ubuntu setup:
```sh
sudo apt update
sudo apt install python3-venv postgresql git
sudo -u postgres createuser --pwprompt cims
sudo -u postgres createdb -O cims cims
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL='postgresql://cims:YOUR_PASSWORD@127.0.0.1/cims'
export SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
flask --app app seed
gunicorn --bind 127.0.0.1:8000 app:app
```
Access from VM browser or SSH local port forwarding. Accounts: officer, officer2, senior, evidence, admin; password pattern Training-USERNAME-2026. Do not reuse passwords. Reset by recreating disposable database and seeding. Nginx not configured in this starter. Git: exclude .venv, .env, __pycache__, database dumps. This prototype has not been integration tested.
