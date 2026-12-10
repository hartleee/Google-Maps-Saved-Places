from dotenv import load_dotenv
import os

# check if .env file exists, and check if gmaps_api key exists in .env file
def check_env_file() -> bool:
    
    # if .env file exists
    if load_dotenv(override=True):                           # https://github.com/theskumar/python-dotenv/issues/321
        if "gmaps_api" in os.environ:        # https://stackoverflow.com/questions/40697845/what-is-a-good-practice-to-check-if-an-environment-variable-exists-or-not
            return os.getenv("gmaps_api") is not None and os.getenv("gmaps_api") != ""
        else:
            return False
    else:
        return False

# return maps api
def get_maps_api() -> str:
    load_dotenv(override=True)
    return str(os.getenv("gmaps_api"))
