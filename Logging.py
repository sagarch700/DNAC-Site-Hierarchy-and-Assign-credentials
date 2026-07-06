import requests
import json
from pprint import pprint

# Disable SSL/TLS Warnings
requests.packages.urllib3.disable_warnings()

# Constant variables
base_url ="https://10.10.20.85"
username = "administrator"
password = "Cisco1234!"

def getToken():
    api = "/dna/system/api/v1/auth/token"
    endpoint = base_url + api
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    response = requests.post(endpoint, auth=(username, password) ,headers=headers, verify=False)
    response = response.json()
    return response["Token"]

def getSite():
    api = "/dna/intent/api/v2/site?groupNameHierarchy=Global/AU/BWW/C01/AU_BWW_C01_FB01/B01/F01"
    endpoint = base_url + api
    token = getToken()
    headers = {
        "X-Auth-Token": token,
        "Content-Type" : "application/json",
        "Accept" : "application/json"
    }
    response = requests.get(endpoint,headers=headers, verify=False)
    response = response.json()
    return response

pprint(getSite(), indent = 4)


