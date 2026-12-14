# GOOGLE MAPS SAVED PLACES
#### Video Demo: 
| Full (5 min) | Shortened (3 min) |
|---|---|
| [![Google Maps Saved Places - Full](https://img.youtube.com/vi/kKaedR5N47o/0.jpg)](https://youtu.be/kKaedR5N47o) | [![Google Maps Saved Places - Short](https://img.youtube.com/vi/GN6xbdqVQxQ/0.jpg)](https://youtu.be/GN6xbdqVQxQ)|

#### Description:
In [Google Maps](https://maps.google.com/), when you save a place to a list, you cannot **sort/filter** that list afterwards. It instead just appears as a list for you to scroll. For instance:
<img src="https://storage.googleapis.com/support-forums-api/attachment/thread-253682155-15289353686512986491.png" width="1000" alt="Screenshot from https://support.google.com/maps/thread/253682155/unable-to-see-all-saved-places-in-shared-map?hl=en">

This project aims to make interacting with such a list more user-friendly, allowing you to sort/filter by the various columns available through Google Maps API. This works similarly to [https://exportgooglemaps.com/](https://exportgooglemaps.com/) but uses [df2tables](https://github.com/ts-kontakt/df2tables) to create an interactive [DataTable](https://datatables.net/).

## Getting Started

### Setup

1. Navigate to [Google Takeout](https://takeout.google.com/) and export your saved places to a .CSV file. Instructions can be found [here](https://exportgooglemaps.com/), specifically be sure to export "Saved" places. This will export all lists each to individual .CSVs, each containing a list of places. <br><img src="https://exportgooglemaps.com/google-takeout-saved.png" width="600" alt="from https://exportgooglemaps.com">
2. Get a Google Maps API key and enable `Places API (New)`. Instructions can be found [here](https://developers.google.com/maps/documentation/places/web-service/get-api-key). 
3. Update the .env file in the project folder with your API key. 

### Executing the program

* Run `project.py` in the main folder to open the interface. 
* In the interface, open the .CSV you wish to process. Be sure the headers `Title`, `Note`, `URL`, `Tags`, and `Comment` are present in the file. 
* Once the .CSV is loaded, make any changes to the cells in the main window of the interface to direct the search. An API search will be conducted for each row and return details for the first place found in the search.
    * If you have entered a `Place ID` for a row, that row's search method will be [Place Details](https://developers.google.com/maps/documentation/places/web-service/place-details). This takes priority over any other existing field.
    * If you have a `Title`, `Address`, or `textQuery` entered, that row's search method will be [Text Search](https://developers.google.com/maps/documentation/places/web-service/text-search). 
    * The field text that will be used to search will be in blue. For Text Search, the priority order is `Address`, then `textQuery`,  and then `Title`. `Address` will be searched as "`Title` at `Address`" (for instance, "Harry's Home at 4 Privet Drive"). `textQuery` will be a string like "pizza in New York" or "shoe stores near Ottawa" or "123 Main Street" ([as described by Google](https://developers.google.com/maps/documentation/places/web-service/text-search)).
* On the left sidebar, select the fields you wish to display. Keep in mind the [pricing](https://developers.google.com/maps/documentation/javascript/usage-and-billing) for each category of fields. 
    * If you select `Current Hours` or `Regular Hours`, then `Time Zone` must also be selected.
    * If you select photos, an additional API call will be made to download the first 3 photos from Google Maps for each place/row to the project folder, in a folder called `images`. If you have already downloaded photos previously for a location, it will use those same photos (at their downloaded resolutions) for any future iterations with the same places instead of making additional API calls. You can specify a max-width/max-height by entering an integer in the input fields. You can also select to embed the photos into the final .HTML file, which will increase file size. If this option is not selected, each image `src` will be a link to the image in the `images` folder. 
* Press `Process Table`. Save the resulting HTML file. It will open automatically. 

### Interacting with the HTML file
* In the HTML file, use the icons for each column to sort/filter. There is also a global search on the top left. 
* You can also reorder columns by dragging column headers. The leftmost column is stickied, so it will always be visible when scrolling horizontally. 
* For `Current Hours` and `Regular Hours`, use the checkmark for `Open Now` to apply that filter, or select a date and press the `Apply Date Selection` button. You can also clear the date input and press the same button to unfilter. 
* Below the global search on the top left, click the downward chevron button to expand more options. You can specify the number of entries per page, and also export the results to .CSV, Excel, or .PDF, or also copy the table to paste somewhere else. 
* Due to some custom JavaScript, the filtering for `Current Hours` or `Regular Hours` or `Types` cannot be cleared using the global `Clear all` button on the top left that appears when filters for other columns are applied. 

## Files & Folders
### project.py
* Primary file that contains code for the GUI and all functions related to the GUI. Creates the main interface with sidebar, instructions, table, and buttons. Includes the function to check the data in the table, call the API on each row (which is a function from another file, `gmaps_api.py`), convert to a Pandas DataFrame, and then render as an HTML DataTable using [df2tables](https://github.com/ts-kontakt/df2tables). 

### gmaps_api.py
* Contains code for the API calls and processing the received JSON. Determines the correct API call to make based on the inputs, cleans the resulting JSON from the API call, and processes images as well if that field/option is selected.

### fields_from_gmaps.py
* Contains all fields from Google Maps for the API call and as well the fields resulting from the API call (for instance, calling a single `Accessibility Options` field in the API returns 4 separate fields in the JSON). Also contains 2 functions for converting field codes to field names and vice versa. 

### updated_template.html
* Contains custom JavaScript to allow a more natural sorting/filtering experience in the resulting HTML. For instance:
    * `Current Hours` & `Regular Hours`: Allow for filtering based on date/time selected using Luxon DateTimes. 
    * `Types`: Allow conversion from original comma-separated string of words to a "tags"-type filter selection, where you can select a word and rows with `Types` containing that word will be shown.
    * `Overall Rating`: Show stars based on the rating. 
    * `Column Reordering`: Ensure that all custom JavaScript functionality works properly with the ColReorder extension. 
    * Styling: Add flair, like flags for `Time Zone`, green checkmark/red x for true/false values, and a colored dot for `Status`.  

### test_project.py
* Used to test the functions of project.py using pytest and pytest-qt. Run using `pytest test_project.py`

### `Tests` Folder
* Contains valid and invalid .CSVs from Google Takeout for testing purposes.

### `Sample Output` Folder
* `Sample JSON`: Contains a sample JSON file for Google Headquarters in California to show what the response for the API looks like.
* **HTML Files**: Contains sample HTML output with all fields selected (and images embedded) that uses the `3 Places` .CSV file and `10 Places` .CSV file from the `Tests` folder.

## Troubleshooting

### 1. The wrong place appeared in the resulting HTML
* Modify the .CSV file directly for that row, by providing an `Address` field or inputting the `Place ID` using Google's lookup found [here](https://developers.google.com/maps/documentation/places/web-service/place-id#find-id). You can also open a .CSV in the interface, modify it after it is loaded, and save your changes back to the .CSV file using the `Save CSV` button. 

### 2. The photos are loading at the wrong height/width
* If you have previously downloaded photos at a resolution you specified (or the default max-width/max-height of 150px), those photos will be used again for any future HTML exports for that place. Find the `Place ID` of a place, navigate to the `images` folder (in the project folder), and then delete the folder with that `Place ID`. You can also delete the `images` folder entirely, and then specify a resolution in the interface to re-download all photos (keep in mind this will incur an additional API call for photos each row). 

### 3. How do I check my API usage and billing?
* Head to the [Google Cloud Console](https://console.cloud.google.com/) to view all API-related metrics. 

## Design Choices

### Built-In Table

* One route I explored was to do all of it within Python and PySide6, where the table in the interface would be updated with the API data. I then found the [itables](https://itables.org/) package and started to build around that. But as I explored DataTables, I found df2tables which had all the table sorting/filtering built out with a nicer interface, and so I decided to use this. 

### Google API 

* This is where a majority of my time was spent. Within the .CSVs from Google Takeout, there were generally two standard fields: the name of the location, and the Google URL. I originally wanted to use the `Place Details (New)` API call to retrieve the details about a place, which required the `Place ID` for each location. So I went down the rabbit hole of trying to determine the `Place ID` from the URL. I found old posts stating that the JSON output from a requests.get of the URL would contain the `Place ID`, so I combed over the JSON, trying to locate that field (which I believe Google updated so it no longer contains the `Place ID`). 
* At one point, I even found that the URL contained a `CID` which could possibly be used on its own to retrieve the details (according to [this post](https://stackoverflow.com/questions/47490721/from-google-maps-cid-to-place-id)) or somehow converted to get the `Place ID` according to [this post](https://www.reddit.com/r/webdev/comments/1sgy026/best_way_to_get_google_place_id_from_cid/). I tested these methods, only to find that Google had updated its processes, so [as of October 2026](https://developers.google.com/maps/documentation/places/web-service/legacy/details), new projects are not able to use this legacy API. 
* I had another idea of trying to extract the coordinates of each location from the URL, especially because there is a [googlemaps](https://pypi.org/project/googlemaps/) library which seemed to use the coordinates. I did see coordinates in the JSON output and started building the process around this, until I discovered that the coordinates were the user's current viewbox coordinates (and not the coordinates of the place), as requests.get does not run JavaScript which is required for Google Maps to work and update the viewbox. I also explored using browser automation (via Selenium and Playwright) to navigate to the URLs in the .CSVs and then to get the coordinates once the viewbox updated. I build this and ran a few small tests which were working well enough, until I started working with more and more rows of data, at which point Google Maps flagged that process as botting.
* I finally resorted to using Google's less accurate `Text Search (New)` instead of somehow converting the URL to be able to use `Place Details (New)`, while still allowing the user to input the `Place ID` manually to initiate a `Place Details (New)` API call if they wished.

### JavaScript and DataTables/df2tables

* In df2tables, there are some options (`js_opts` and `render_opts`) which allow you to include DataTables configuration options. I explored this a bit, trying to get some of the sorting/filtering working for the `Types` column (containing a comma-separated string of types for each row), building around the [DataTables searchList](https://datatables.net/ref/core/content/searchList) and [DataTables Tags](https://datatables.net/ref/editor/field/tags) features. But these did not seem to have enough functionality built in between the translation layer of df2tables and the DataTables functions within to accomplish what I wanted (plus each test of modified code required running another set of API calls), so I ended up using JavaScript instead. 
* There were some issues with an early version of my JavaScript and the [DataTables colReorder extension](https://datatables.net/manual/extensions/colreorder/), as it re-creates DOM elements when called and resulting in my code being called exponentially. So I modified my JavaScript around this to ensure this worked properly.
* There were some issues with implementing the Luxon **DateTime** object, as there is also a [DataTables **DateTime** object](https://datatables.net/manual/extensions/datetime/) (which can use Luxon formatting but [does not have all of the Luxon functions](https://datatables.net/ref/datetime/api/)). I went with the DataTables DateTime object initially, but ran into issues when trying to convert to UTC to standardize for comparing times, and ended up switching to Luxon which included a function for [converting to UTC](https://moment.github.io/luxon/#/zones?id=creating-datetimes-in-a-zone) and supporting [timezones](https://moment.github.io/luxon/#/zones?id=creating-datetimes) in the standard [IANA format](https://moment.github.io/luxon/#/zones?id=iana-support) (that is also the format exported from Google Takeout).

## License

This project is licensed under the MIT License - see the LICENSE file for details

## Acknowledgments

* Tomasz ([Github](https://github.com/ts-kontakt)) for **df2tables** found here: https://github.com/ts-kontakt/df2tables
* Martin Fitzpatrick ([PythonGUIs](https://www.pythonguis.com/authors/martin-fitzpatrick/)) for editable QTableView in PySide6, found here: https://www.pythonguis.com/faq/editing-pyside6-tableview/
* Luxon: https://moment.github.io/luxon/#/
* Dominique Pizzie ([@DomPizzie](https://twitter.com/dompizzie)) for the **readme.md** template, found here: https://gist.github.com/DomPizzie/7a5ff55ffa9081f2de27c315f5018afc
* https://github.com/github/gitignore for the Python gitignore template. 
