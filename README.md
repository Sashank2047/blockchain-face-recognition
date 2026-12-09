# blockchain-face-recognition
A blockchain-based face detection and recognition system designed to support secure criminal identification, decentralized data storage, and tamper-resistant management of facial records using blockchain technology.


###Cmds to run the project: 

1. cd criminal_id_system
2. 'pip install -r requirements.txt' If requirements.txt not working, install them manually using below cmds
python -m pip install --upgrade pip
pip install "numpy>=1.24.0,<2.0"   
pip install "Django>=4.2,<5.0"
pip install Pillow
pip install deepface
pip install opencv-python
pip install "web3>=6.11.0"
pip install python-dotenv
3. venv\Scripts\python manage.py runserver
or
If 'File cannot be loaded because running scripts is disabled on this system' error occurs, 
"Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass" - run this cmd or skip this step if error doesn't show up
.\venv\Scripts\Activate.ps1
python manage.py runserver

=============
Admin credentials: (we can find at config/settings.py)
admin
admin@123
------------
Officer credentials:
You can add them through the admin portal
==============

# If Virtual environment is linked to another user/env, run below cmds
Remove-Item -Recurse -Force .\venv
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
