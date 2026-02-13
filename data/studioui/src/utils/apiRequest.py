import requests
from playui.util.utils import CommonUtils
import json
from playui.util.testDataReader import DataReader


class ApiRequest:
    @staticmethod
    def get_request(url, headers=None):
        """ this method is use for sending get http request
        Args:
            url (type str): mandatory
            headers(type json):optional
        Returns: Response
        """
        resp = requests.get(url, headers=headers, verify=False, cert=False)
        CommonUtils.print_request_details(url=url, request_header=headers, status_code = resp.status_code, response_body=resp.text, response_headers = resp.headers)
        return resp

    @staticmethod
    def post_request(url, body, headers=None):
        """ this method is use for sending post http request
        Args:
            url (type str): mandatory
            body (type RequestBody):mandatory
            headers (type json): optional
        Returns: Response
        """
        if isinstance(body, str):
            resp = requests.post(url, data=body, headers=headers, verify=False, cert=False)
            CommonUtils.print_request_details(url=url, request_header=headers, status_code = resp.status_code, response_body=resp.json(), response_headers = resp.headers, request_body=body)        
        else:    
            resp = requests.post(url, data=body.to_json(), headers=headers, verify=False, cert=False)
            CommonUtils.print_request_details(url=url, request_header=headers, status_code = resp.status_code, response_body=resp.json(), response_headers = resp.headers, request_body=body.to_json())
        return resp

    @staticmethod
    def put_request(url, body=None, headers=None):
        """ this method is use for sending put http request
        Args:
            url (type str): mandatory            
            headers (type json): optional
            body (type RequestBody) : optional
        Returns: Response
        """
        if body is not None:
            resp = requests.put(url, data=body.to_json(), headers=headers, verify=False, cert=False)
            CommonUtils.print_request_details(url=url, request_header=headers, status_code = resp.status_code, response_body=resp.text, response_headers = resp.headers, request_body=body.to_json())
        elif isinstance(body, str):
            resp = requests.put(url, data=body, headers=headers, verify=False, cert=False)
            CommonUtils.print_request_details(url=url, request_header=headers, status_code = resp.status_code, response_body=resp.json(), response_headers = resp.headers, request_body=body)        
        else:
            resp = requests.put(url, headers=headers, verify=False, cert=False)
            CommonUtils.print_request_details(url=url, request_header=headers, status_code = resp.status_code, response_body=resp.text, response_headers = resp.headers)
        return resp

    @staticmethod
    def patch_request(url, body, headers=None):
        """ this method is use for sending patch http request
        Args:
            url (type str): mandatory            
            headers (type json): optional
            body : mandatory
        Returns: Response
        """
        if isinstance(body, str):
            resp = requests.patch(url, data=body, headers=headers, verify=False, cert=False)
            CommonUtils.print_request_details(url=url, request_header=headers, status_code = resp.status_code, response_body=resp.json(), response_headers = resp.headers, request_body=body)        
        else:
            resp = requests.patch(url, data=body.to_json(), headers=headers, verify=False, cert=False)
            CommonUtils.print_request_details(url=url, request_header=headers, status_code = resp.status_code, response_body=resp.json(), response_headers = resp.headers, request_body=body.to_json())
        return resp

    @staticmethod
    def delete_request(url, headers=None):
        """ this method is use for sending delete http request 
        Args:
            url (type str): mandatory
            headers(type json): optional
        """
        resp = requests.delete(url, headers=headers, verify=False, cert=False)
        CommonUtils.print_request_details(url=url, request_header=headers, status_code = resp.status_code, response_body=resp.text)
        return resp

    @staticmethod
    def head_request(url, headers=None):
        """ this method is use for sending delete http request
        Args:
            url (type str): mandatory
            headers(type json): optional
        """
        resp = requests.head(url, headers=headers, verify=False, cert=False)
        CommonUtils.print_request_details(url=url, request_header=headers, status_code = resp.status_code, response_body=resp.text)
        return resp
        
class RequestBody:
    json_obj = None
    def to_json(self):
        if self.json_obj is not None:
            return json.dumps(self.json_obj, default=lambda o: o.__dict__, sort_keys=True, indent=4)
        else:
            return json.dumps(self, default=lambda o: o.__dict__, sort_keys=True, indent=4)
    
class JsonFileObject(RequestBody):
    def __init__(self, file_name, json_data=None, old=None, new=None):
        """This method is use to conver json file to python object. 

        Args:
            file_name (type: json file): mandatory
            json_data (type: dictionary): optional. Defaults to None.
            old (type: str): optional. Defaults to None.
            new (type: str): optional. Defaults to None.
        """
        if json_data and old is not None:
            self.json_obj = DataReader.read_request_body(file_name, json_data, old, new) 
        elif json_data is not None:
            self.json_obj = DataReader.read_request_body(file_name, json_data) 
        else:
            self.json_obj = DataReader.read_request_body(file_name)
    
    