fields_from_gmaps = [
    ("Essential IDs", {
        'Place ID': 'id',
        'Photos': 'photos'
        }),
    ("Essentials", {
        'Address': 'formattedAddress',
        'Latitude/Longitude': 'location',
        'Types': 'types'
        }),
    ("Pro", {
        'Accessibility': 'accessibilityOptions',
        'Status': 'businessStatus',
        'Time Zone': 'timeZone',
        'Opening Date': 'openingDate'
    }),
    ("Enterprise", {
        'Current Hours': 'currentOpeningHours',
        'Regular Hours': 'regularOpeningHours',
        'Phone Number': 'nationalPhoneNumber',
        'Price Level': 'priceLevel',
        'Price Range': 'priceRange',
        'Overall Rating': 'rating',
        'Rating Count': 'userRatingCount'
        }),
    ("Enterprise + Atmosphere", {
        'Allows Dogs': 'allowsDogs',
        'Curbside Pickup': 'curbsidePickup',
        'Delivery': 'delivery',
        'Dine In': 'dineIn',
        'Summary': 'editorialSummary',
        'Good for Children': 'goodForChildren',
        'Good for Groups': 'goodForGroups',
        'Good for Watching Sports': 'goodForWatchingSports',
        'Live Music': 'liveMusic',
        'Menu for Children': 'menuForChildren',
        'Parking Options': 'parkingOptions',
        'Payment Options': 'paymentOptions',
        'Outdoor Seating': 'outdoorSeating',
        'Reservable': 'reservable',
        'Restroom': 'restroom',
        'Serves Beer': 'servesBeer',
        'Serves Breakfast': 'servesBreakfast',
        'Serves Brunch': 'servesBrunch',
        'Serves Cocktails': 'servesCocktails',
        'Serves Coffee': 'servesCoffee',
        'Serves Dessert': 'servesDessert',
        'Serves Dinner': 'servesDinner',
        'Serves Lunch': 'servesLunch',
        'Serves Vegetarian Food': 'servesVegetarianFood',
        'Serves Wine': 'servesWine',
        'Takeout': 'takeout'
    })
]

# https://developers.google.com/maps/documentation/places/web-service/reference/rest/v1/places#accessibilityoptions
accessibilityOptions_fields = {
    'Wheelchair Accessible Parking': 'wheelchairAccessibleParking',
    'Wheelchair Accessible Entrance': 'wheelchairAccessibleEntrance',
    'Wheelchair Accessible Restroom': 'wheelchairAccessibleRestroom',
    'Wheelchair Accessible Seating': 'wheelchairAccessibleSeating'
}

# https://developers.google.com/maps/documentation/places/web-service/reference/rest/v1/places#parkingoptions
parkingOptions_fields = {
    'Free Parking Lot': 'freeParkingLot',
    'Paid Parking Lot': 'paidParkingLot',
    'Free Street Parking': 'freeStreetParking',
    'Paid Street Parking': 'paidStreetParking',
    'Valet Parking': 'valetParking',
    'Free Garage Parking': 'freeGarageParking',
    'Paid Garage Parking': 'paidGarageParking'
}

# https://developers.google.com/maps/documentation/places/web-service/reference/rest/v1/places#paymentoptions
paymentOptions_fields = {
    'Accepts Credit Cards': 'acceptsCreditCards',
    'Accepts Debit Cards': 'acceptsDebitCards',
    'Accepts Cash Only': 'acceptsCashOnly',
    'Accepts NFC': 'acceptsNfc'
}

# https://developers.google.com/maps/documentation/places/web-service/reference/rest/v1/places#pricelevel
priceLevel_fields = {
    'Unspecified': 'PRICE_LEVEL_UNSPECIFIED',
    'Free': 'PRICE_LEVEL_FREE',
    'Inexpensive': 'PRICE_LEVEL_INEXPENSIVE',
    'Moderate': 'PRICE_LEVEL_MODERATE',
    'Expensive': 'PRICE_LEVEL_EXPENSIVE',
    'Very Expensive': 'PRICE_LEVEL_VERY_EXPENSIVE'
}

# https://developers.google.com/maps/documentation/places/web-service/reference/rest/v1/places#businessstatus
businessStatus_fields = {
    'Unspecified': 'BUSINESS_STATUS_UNSPECIFIED',
    'Operational': 'OPERATIONAL',
    'Closed Temporarily': 'CLOSED_TEMPORARILY',
    'Closed Permanently': 'CLOSED_PERMANENTLY',
    'Opening in the Future': 'FUTURE_OPENING'
}

photos_headers = [
    'Photo 1',
    'Photo 2',
    'Photo 3'
]

fields_for_columnDefs = {
    'Title': [
        {'width': '220px'},
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'URL': [
        {'columnControl': ["order", ["title", "search"]]}
    ],
    'Address': [
        {'width': '220px'},
        {'columnControl': ["order", ["title", "search"]]}
    ],
    'Place ID': [
        {'columnControl': ["order", ["title", "search"]]}
    ],
    'Latitude/Longitude': [
        {'columnControl': ["order", ["title", "search"]]}
    ],
    'Types': [
        {'width': '220px'},
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Status': [
        {'width': '220px'},
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Time Zone': [
        {'width': '220px'},
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Opening Date': [
        {'width': '220px'},
        {'columnControl': ["order", ["title", "search"]]}
    ],
    'Current Hours': [
        {'width': '220px'},
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Regular Hours': [
        {'width': '220px'},
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Phone Number': [
        {'columnControl': ["order", ["title", "search"]]}
    ],
    'Price Level': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Price Range': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Overall Rating': [
        {'render': ['number', ',', '.', 1]},
        {'columnControl': ["order", ["title", "search"]]}
    ],
    'Rating Count': [
        {'render': ['number', ',', '.', 0]},
        {'columnControl': ["order", ["title", "search"]]}
    ],
    'Allows Dogs': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Curbside Pickup': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Delivery': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Dine In': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Summary': [
        {'columnControl': ["order", ["title", "search"]]}
    ],
    'Good for Children': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Good for Groups': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Good for Watching Sports': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Live Music': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Menu for Children': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Outdoor Seating': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Reservable': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Restroom': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Serves Beer': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Serves Breakfast': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Serves Brunch': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Serves Cocktails': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Serves Coffee': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Serves Dessert': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Serves Dinner': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Serves Lunch': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Serves Vegetarian Food': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Serves Wine': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Takeout': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Wheelchair Accessible Parking': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Wheelchair Accessible Entrance': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Wheelchair Accessible Restroom': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Wheelchair Accessible Seating': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Free Parking Lot': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Paid Parking Lot': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Free Street Parking': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Paid Street Parking': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Valet Parking': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Free Garage Parking': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Paid Garage Parking': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Accepts Credit Cards': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Accepts Debit Cards': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Accepts Cash Only': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ],
    'Accepts NFC': [
        {'columnControl': ["order", ["title", "searchList"]]}
    ]
}

# convert list of fields from (codes to names) or (names to codes), based on return_type ("name" or "code")
def convert_fields(some_list: list, return_type: str) -> list:
    '''
    Convert a list of Google Maps fields from the name to the code, or code to name, depending on return_type. 

    Parameters:
    some_list (list): List of str fields (either field codes or field names)
    return_type (str): Resulting field type you wish to return, either "name" (or "names" or "n") or "code" (or "codes" or "c") 

    Returns:
    list: List of converted str fields
    '''

    if return_type:
        output = []
        for field in some_list:
            for section in fields_from_gmaps:
                if return_type.lower() in ('name','names','n'):     # provided code, want name
                    if field in section[1].values():
                        output.extend([key for key, val in section[1].items() if field == val])        # https://www.geeksforgeeks.org/python/python-get-key-from-value-in-dictionary/
                        break
                elif return_type.lower() in ('code','codes','c'):   # provided name, want code
                    if field in section[1].keys():
                        output.extend([val for key, val in section[1].items() if field == key])
                        break
                else:
                    raise ValueError("Return_type not in accepted values")
        return output
    else:
        raise ValueError("Please specify a return_type")


# convert field from (code to name) or (name to code), based on return_type ("name" or "code")
def convert_field(some_str: str, return_type: str) -> str:
    '''
    Convert a single str of a Google Maps field from the name to the code, or code to name, depending on return_type. 

    Parameters:
    some_str (str): Str field (either field code or field name)
    return_type (str): Resulting field type you wish to return, either "name" (or "names" or "n") or "code" (or "codes" or "c") 

    Returns:
    str: Converted str field
    '''

    if return_type:
        output = ''
        for section in fields_from_gmaps:
            if return_type.lower() in ('name','names','n'):     # provided code, want name
                if some_str in section[1].values():
                    reversed_dict = dict((v,k) for k,v in section[1].items())            # https://stackoverflow.com/questions/8023306/get-key-by-value-in-dictionary
                    output = reversed_dict.get(some_str, '')
                    break
            elif return_type.lower() in ('code','codes','c'):   # provided name, want code
                if some_str in section[1].keys():
                    output = section[1].get(some_str, '')
                    break
            else:
                raise ValueError("Return_type not in accepted values")
        return output
    else:
        raise ValueError("Please specify a return_type")
