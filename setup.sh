python3 -m venv .venv
echo '.venv' >> .gitignore
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
