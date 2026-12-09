import os
import logging
from pathlib import Path
logging.basicConfig(level=logging.INFO, format='[%(asctime)s]: %(message)s')

list_of_files = [
    'src/__init__.py',
    'src/helper.py',
    'src/prompt.py',
    'setup.py',
    'app.py',
    'reasearch/trail.ipynb',
    'test.py'
]

for filePath in list_of_files:
    filePath = Path(filePath)
    fileDir, fileName = os.path.split(filePath)

    if(fileDir != ''):
        os.makedirs(fileDir,exist_ok=True) 

    if (not os.path.exists(filePath)) or (os.path.getsize(filePath) == 0):
        with open (filePath, 'w') as file:
            pass
            logging.info(f"Creating Empty File: {filePath}")

    else :
        logging.info(f'File with path {fileName} already exists')