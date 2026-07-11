import os
from dotenv import load_dotenv

# 1. Load the .env file (since it's in the same folder, we don't need a complex path)
load_dotenv()

# 2. TELL KAGGLE WHERE TO LOOK: 
# Since you smartly created a .kaggle folder inside your airflow directory,
# we can force the Kaggle API to look there instead of your default Windows user folder.
current_dir = os.path.dirname(os.path.abspath(__file__))
os.environ['KAGGLE_CONFIG_DIR'] = os.path.join(current_dir, '.kaggle')

# 3. ONLY NOW do we import Kaggle. 
# It will check the KAGGLE_CONFIG_DIR we just set, find your kaggle.json/access_token, and authenticate!
from kaggle.api.kaggle_api_extended import KaggleApi

def trigger_kaggle_notebook():
    api = KaggleApi()
    api.authenticate()
    print("Authenticated successfully!")
    
    # Example: Push the notebook to Kaggle
    # Make sure kernel-metadata.json is configured properly
    api.kernels_push(current_dir)
    print("Notebook triggered!")

if __name__ == "__main__":
    trigger_kaggle_notebook()