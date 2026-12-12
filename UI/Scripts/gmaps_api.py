import requests
from pathlib import Path
import importlib
import base64
import datetime

from UI.Scripts.env_file import get_maps_api
from UI.Scripts.fields_from_gmaps import convert_field

maps_api_key = get_maps_api()


# =====================
# CALL API FOR EACH ROW
# =====================

# --- loop through each row, call appropriate gmaps API (Place ID or text search), then clean the resulting JSON. Text search: https://developers.google.com/maps/documentation/places/web-service/text-search. Place ID: https://developers.google.com/maps/documentation/places/web-service/place-details. ---

def update_data_through_api(input_data: list, fields_to_query: list, photo_width: int = 150, photo_height: int = 150, embed_photos: bool = False) -> list:

    # https://stackoverflow.com/questions/77890446/how-to-call-via-google-places-apinew-text-search-id-only-in-python
    # Source - https://stackoverflow.com/a/77906758
    # Posted by Emil Haas
    # Retrieved 2026-11-04, License - CC BY-SA 4.0

    index_place_id = input_data[0].index('Place ID')
    index_address = input_data[0].index('Address')
    index_textQuery = input_data[0].index('textQuery')
    index_title = input_data[0].index('Title')

    for i, row in enumerate(input_data):

        # skip header row or if no values in four fields
        if i != 0:
            if not row[index_place_id].strip() and not row[index_address].strip() and not row[index_textQuery].strip() and not row[index_title].strip():
                continue 

            else:
                output_json = dict()
                add_places = ""
                search_query = ""
                
                # Check, is it either Place ID or Text Search? 
                if row[index_place_id].strip():            
                    url = "https://places.googleapis.com/v1/places/" + row[index_place_id].strip()

                else:
                    # run textSearch using address, textquery, or title
                    url = 'https://places.googleapis.com/v1/places:searchText'
                    add_places = "places."

                    if row[index_address].strip():
                        search_query = row[index_title] + " at " + row[index_address]
                    elif row[index_textQuery].strip():
                        search_query = row[index_textQuery]
                    elif row[index_title].strip():
                        search_query = row[index_title]
        

                # build fields based on fields_to_query and whether it is place_id search or textQuery search, then add to FieldMask
                fields_for_mask = ""
                for field in fields_to_query:
                    if field != fields_to_query[:-1]:
                        if row[index_place_id].strip():
                            fields_for_mask += field + ","
                        else:
                            fields_for_mask += add_places + field + ","
                    else:
                        if row[index_place_id].strip():
                            fields_for_mask += field
                        else:
                            fields_for_mask += add_places + field

                headers = {
                    'Content-Type': 'application/json',
                    'X-Goog-Api-Key': maps_api_key,
                    'X-Goog-FieldMask': fields_for_mask
                }

                if search_query:
                    # Define the data payload for the POST request
                    data = {
                        'textQuery': search_query,
                        'pageSize': 1
                    }
                
                    # Make the POST request for text search
                    response = requests.post(url, headers=headers, json=data)
                else:
                    # make the GET request for placeID search
                    response = requests.get(url, headers=headers)

                # Check if the request was successful
                if response.status_code == 200:
                    output_json = response.json()

                    if output_json != {}:
                        if search_query:
                            output_json = output_json['places'][0]

                        clean_json(row, fields_to_query, output_json, input_data)

                    else:
                        print("Error: Request successful, but JSON is empty for row.")

                else:
                    print(f"Error: {response.status_code}, {response.text}")


    if 'accessibilityOptions' in fields_to_query:
        expand_columns(input_data, 'accessibilityOptions')

    if 'parkingOptions' in fields_to_query:
        expand_columns(input_data, 'parkingOptions')

    if 'paymentOptions' in fields_to_query:
        expand_columns(input_data, 'paymentOptions')

    if 'photos' in fields_to_query:
        process_images(input_data, photo_width, photo_height, embed_photos)
        
    return input_data


# ==========
# CLEAN JSON
# ==========

# --- loop through added field codes, populate with proper formatted values from json ---

def clean_json(some_row, some_list, some_json, some_data) -> None:
    for field_code in some_list:
        json_for_field = some_json.get(field_code)
        if json_for_field:

            field_name_index = some_data[0].index(convert_field(field_code, 'name'))

            match field_code:
                
                case 'timeZone':
                    some_row[field_name_index] = json_for_field["id"]

                # if regularOpeningHours, return value of "weekdayDescriptions" key
                case 'regularOpeningHours' | 'currentOpeningHours':
                    list_of_hours = json_for_field["weekdayDescriptions"]
                    list_of_hours = [s.replace('–', ' to ').encode('ASCII','ignore').decode() for s in list_of_hours]   # https://www.reddit.com/r/learnpython/comments/lg81p7/how_do_i_clean_all_the_unicode_mess_from_json/ and https://www.geeksforgeeks.org/python/python-replace-substring-in-list-of-strings/
                    list_of_hours = '<br>'.join(list_of_hours)
                    some_row[field_name_index] = list_of_hours
                
                case 'location':
                    some_row[field_name_index] = (json_for_field["latitude"], json_for_field['longitude'])
                
                case 'businessStatus':
                    status_fields = get_from_module('UI.Scripts.fields_from_gmaps', 'businessStatus_fields')
                    if status_fields:
                        status_fields_reversed = dict((v,k) for k,v in status_fields.items())
                        some_row[field_name_index] = status_fields_reversed[json_for_field]
                    else:
                        some_row[field_name_index] = json_for_field

                case 'priceLevel':
                    price_level_fields = get_from_module('UI.Scripts.fields_from_gmaps', 'priceLevel_fields')
                    if price_level_fields:
                        price_level_fields_reversed = dict((v,k) for k,v in price_level_fields.items())
                        some_row[field_name_index] = price_level_fields_reversed[json_for_field]
                    else:
                        some_row[field_name_index] = json_for_field

                case 'priceRange':
                    some_row[field_name_index] = f"{json_for_field['startPrice']['units']} {json_for_field['startPrice']['currencyCode']} to {json_for_field['endPrice']['units']} {json_for_field['endPrice']['currencyCode']}"

                case 'editorialSummary':
                    some_row[field_name_index] = json_for_field['text']

                case 'openingDate':
                    some_opening_date = datetime.datetime(json_for_field['year'], json_for_field['month'], json_for_field['day'])
                    some_row[field_name_index] = some_opening_date.strftime("%x")

                case _:
                    some_row[field_name_index] = json_for_field



# ==============
# EXPAND COLUMNS
# ==============

# --- Assume data (nested list) contains API data in one cell that needs to be expanded. With that data, use some_header_code to expand/add necessary columns based on appropriate field dict from fields_from_gmaps. For example, if accessibilityOptions is the code, add 4 columns for each row from "accessibilityOptions_fields" dict in fields_from_gmaps, and then fill in values from the original "Accessibility" column containing the API data. Then delete the original "Accessibility" column ---

def expand_columns(data: list, some_header_code: str) -> None:

    some_header_name = convert_field(some_header_code, 'name')
    fields_container_name = some_header_code + '_fields'
    fields_container = dict()

    # using importlib, get the appropriate field container from fields_from_gmaps.py
    fields_container = get_from_module('UI.Scripts.fields_from_gmaps', fields_container_name)

    if fields_container:

        # store original column index where API data exists 
        field_original_index = data[0].index(some_header_name)

        for i, row in enumerate(data):

            # if header row, add header names from field container keys
            if i == 0:
                data[0].extend(header_key for header_key in fields_container.keys())

            # if data row, append appropriate value from original API data column, or add blank
            else:
                for _, v in fields_container.items():
                    try:
                        row.append(row[field_original_index][v])

                    except IndexError, ValueError, KeyError, TypeError:
                        row.append(None)

        for each_row in data:
            # remove original column at the end
            del each_row[field_original_index]        # https://stackoverflow.com/questions/22800028/remove-a-column-from-a-nested-list-in-python
    else:
        raise AttributeError(f"Module could not be imported. '{some_header_code}_fields' could not be found in fields_from_gmaps.py.")

# ===============
# GET FROM MODULE
# ===============

def get_from_module(module, attr_name):     # https://stackoverflow.com/questions/69648416/how-to-load-python-files-dynamcially-with-importlib
    module = importlib.import_module(module)
    try:
        return getattr(module, attr_name)
    except AttributeError:
        return None
    

# ==============
# PROCESS IMAGES
# ==============

# --- if photos, JSON will have raw photos data. Check first to see if there are existing files saved (and use if they exist), otherwise create image files using raw data. Embed photos if needed ---

def process_images(some_input_data, some_width, some_height, embed_photos) -> None:
    img_types = {   # https://stackoverflow.com/questions/72240394/how-to-get-image-from-bytes-in-python
        b'\xFF\xD8\xFF\xDB': 'jpg',
        b'\xFF\xD8\xFF\xE0': 'jpg',
        b'\xFF\xD8\xFF\xEE': 'jpg',
        b'\xFF\xD8\xFF\xE1': 'jpg',
        b'\x47\x49\x46\x38\x37\x61': 'gif',
        b'\x47\x49\x46\x38\x39\x61': 'gif',
        b'\x42\x4D': 'bmp',
        b'\x89\x50\x4E\x47\x0D\x0A\x1A\x0A': 'png'
    }

    photo_names = get_from_module('UI.Scripts.fields_from_gmaps', 'photos_headers')

    if photo_names:

        current_directory = Path.cwd()

        photos_index = some_input_data[0].index('Photos')
        place_id_index = some_input_data[0].index('Place ID')

        photos_url_base = "https://places.googleapis.com/v1/"


        for i, row in enumerate(some_input_data):

            # if header row
            if i == 0:
                some_input_data[0].extend(header for header in photo_names)

            else:
                # create folders for images if it does not already exist
                images_folder_path = current_directory / 'images' / row[place_id_index]

                if not images_folder_path.exists():
                    images_folder_path.mkdir(parents=True, exist_ok=True)

                for name in photo_names:

                    # list current photos without extension
                    p = list(images_folder_path.glob('**/*'))     # https://stackoverflow.com/questions/39909655/listing-of-all-files-in-directory
                    current_image_files = [x.stem for x in p if x.is_file()]

                    # if filename does not exist (Photo 1, Photo 2, Photo 3), need to call API
                    if name not in current_image_files:

                        # get num from end of header str, subtract 1 to get index (for picking 1st, 2nd, 3rd image from json images dict)
                        photo_num = int(name[-1]) - 1

                        photo_name = row[photos_index][photo_num].get('name')

                        if photo_name:

                            # call API
                            some_image = requests.get(photos_url_base + photo_name + '/media?maxHeightPx='+str(some_height)+'&maxWidthPx='+str(some_width)+'&key=' + maps_api_key).content

                            # get image extension
                            for k, v in img_types.items():
                                if some_image.startswith(k):
                                    img_type = '.' + v
                                    break
                            
                            else:
                                img_type = None
                            
                            if img_type:
                                # embed in file: https://stackoverflow.com/questions/2807251/can-i-embed-a-png-image-into-an-html-page
                                if embed_photos:
                                    img_type_without_dot = img_type.replace(".","")
                                    image_encoded_decoded = base64.b64encode(some_image).decode("utf-8")
                                    row.append(f'<img src="data:image/{img_type_without_dot};base64,{image_encoded_decoded}" width="{some_width}px" />')

                                # link from imagesfolder
                                else:
                                    image_file_full_path = (images_folder_path / name).with_suffix(img_type)

                                    # save image file to disk and set row
                                    f = open(image_file_full_path, 'wb')     # https://www.geeksforgeeks.org/python/how-to-download-an-image-from-a-url-in-python/
                                    f.write(some_image)
                                    f.close()

                                    row.append(f'<img src="{image_file_full_path}" width="{some_width}px" />')
                            
                            # if unknown image extension
                            else:
                                row.append(None)

                        # if couldn't get photo name
                        else:
                            row.append(None)

                    # if filename does already exist (Photo 1, Photo 2, Photo 3), find the filepath to the existing file and set row
                    else:
                        found = ""
                        if embed_photos:
                            for existing_img_file_full_path in p:
                                if existing_img_file_full_path.stem == name:
                                    with open(existing_img_file_full_path, "rb") as some_image_file:
                                        found = base64.b64encode(some_image_file.read()).decode("utf-8")    # https://gist.github.com/florian-obradovic/c23cc6d7702fe29b8e6227b1bd156ed7
                            img_file_ext = Path(existing_img_file_full_path).suffix
                            img_file_ext_without_dot = img_file_ext.replace(".","")
                            
                            row.append(f'<img src="data:image/{img_file_ext_without_dot};base64,{found}" width="{some_width}px" />')
                        else:
                            for existing_img_file_full_path in p:
                                if existing_img_file_full_path.stem == name:
                                    found = str(existing_img_file_full_path)

                            row.append(f'<img src="{found}" width="{some_width}px" />')

                # remove original Photos column at the end for each data row
                del row[photos_index]        # https://stackoverflow.com/questions/22800028/remove-a-column-from-a-nested-list-in-python

        # delete the original Photos header  
        del some_input_data[0][photos_index]