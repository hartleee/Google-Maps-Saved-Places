import csv

# https://stackoverflow.com/questions/24662571/python-import-csv-to-list
# https://docs.python.org/3/library/csv.html

def open_csv(filepath:str) -> list:
    with open(filepath, newline='', encoding='utf-8') as csvfile:
        csv_reader = csv.reader(csvfile)

        csv_reader_list = list(csv_reader)

        # if empty csv or only header row
        if len(csv_reader_list) <= 1:
            return list(csv_reader_list)
        
        else:
            # return rows where not all values are ''
            return [row for row in csv_reader_list if not all(value == '' for value in row)]     # https://stackoverflow.com/questions/73707886/python-removing-empty-rows-or-columns-in-a-list-of-lists


# https://www.geeksforgeeks.org/python/python-save-list-to-csv/
def save_csv_to_file(list, filepath:str) -> bool:
    try:
        # save to same csv
        with open(filepath,'w', newline='') as csvfilewrite:
            writer = csv.writer(csvfilewrite)
            writer.writerows(list)
        return True
    except csv.Error:
        return False