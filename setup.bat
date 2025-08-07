python -m venv venv
call venv\Scripts\activate.bat
python.exe -m pip install --upgrade pip
pip install -r requirements.txt

python main.py >> log/error.log 2>&1

deactivate
pause