import csv
import json
import openpyxl
from jsonpath_ng import jsonpath, parse
import os

from playui.util.utils import CommonUtils


class DataReader:
    @staticmethod
    def read_data_from_csv(file_name):
        """this method is use to read test data from csv file
        Args:
            file_name (type str): mandatory
        Returns: List
        """
        # create empty list
        data_list = []
        # open csv file
        if os.path.exists("data/ui_test_data/" + file_name):
            csv_data = open("data/ui_test_data/" + file_name, 'r')
        else:
            csv_data = open("data/" + file_name, 'r')
        reader = csv.reader(csv_data)
        next(reader)
        # Add csv rows into list
        for rows in reader:
            data_list.append(rows)

        return data_list

    @staticmethod
    def read_data_from_excel(file_name, sheet_name):
        """this method is use to read test data from excel file
        Args:
            file_name (type str): mandatory
            sheet_name (type str): mandatory
        Returns: List
        """
        # create empty list
        main_list = []
        # To load Workbook
        if os.path.exists('data/ui_test_data/' + file_name):
            wb = openpyxl.load_workbook('data/ui_test_data/' + file_name)
        else:
            wb = openpyxl.load_workbook('data/' + file_name)
        sh = wb[sheet_name]
        # To count number of rows and columns
        num_of_rows = sh.max_row
        num_of_columns = sh.max_column
        for i in range(2, num_of_rows + 1):
            data_list = []
            for j in range(1, num_of_columns + 1):
                data_list.insert(j, sh.cell(i, j).value)
            main_list.insert(i, data_list)

        return main_list

    @staticmethod
    def read_data_from_json(file_name):
        """this method is use to read test data from json file
        Args:
            file_name (type str): mandatory
        Returns: List
        """
        # create empty list
        data_list = []
        # read json file
        if os.path.exists("data/ui_test_data/" + file_name):
            json_file = open("data/ui_test_data/" + file_name, 'r')
        else:
            json_file = open("data/" + file_name, 'r')
        json_data = json_file.read()
        # parse file
        json_obj = json.loads(json_data)
        # add json data in list
        for i in json_obj:
            data_list.append(json_obj[i])

        return [data_list]

    @staticmethod
    def read_request_body(file_name, json_data=None, old=None, new=None):
        """this method is use to convert json data from json file to dict
        Args:
            file_name (type str): mandatory
            json_data (type dictionary) : optional
            old (type str) : optional
            new (type str) : optional
        Returns: dict
        """
        if os.path.exists("data/api_test_data/" + file_name):
            json_file = open("data/api_test_data/" + file_name, 'r')
        else:
            json_file = open("data/" + file_name, 'r')
        dict_data = json.load(json_file)
        if json_data is not None:
            for key, value in json_data.items():
                jsonpath_expr = parse('$.'+key)
                jsonpath_expr.find(dict_data)
                jsonpath_expr.update(dict_data, value)
        if old is not None:
            CommonUtils.update_request_or_response_body(dict_data, old, new)
                                    
        return dict_data
   
    @staticmethod
    def read_xml_body(file_name):
        if os.path.exists("data/api_test_data/"+file_name):
            return open("data/api_test_data/"+file_name).read()
        else:
            return open("data/"+file_name).read()
