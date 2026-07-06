import requests
from requests.auth import HTTPBasicAuth
import yaml
import time

import urllib3
urllib3.disable_warnings()

BASE_URL = "https://10.10.20.185"
AUTH_URL = "/dna/system/api/v1/auth/token"
USERNAME = "administrator"
PASSWORD = "Cisco1234!"
CLI_USER = "cisco"
CLI_PASS = "cisco"
SNMP_RO = "R0"
SNMP_DES = "Python_SNMP_RO"
TARGET_SITE = "Global/AU/MEL/C01/AU_MEL_C01_FB001/B001"
CLI_ID = "ccc88261-9db0-40ab-90a8-e660c8b4ae8a"
SNMP_ID = "5196dfd1-9fc7-49ae-89d1-dc947724a7d6"
SITE_ID = "46e4c4db-1869-4ac5-bafa-d299ac8e8f92"
DISCOVERY_IP_RANGE = "10.10.20.178-10.10.20.178"

def get_auth_token():
    response = requests.post(BASE_URL + AUTH_URL, auth=HTTPBasicAuth(USERNAME, PASSWORD), verify=False)
    response.raise_for_status()
    return response.json()["Token"]


def get_site_id(token, site_name_hierarchy):
    url = f"{BASE_URL}/dna/intent/api/v1/site"
    headers = {"X-Auth-Token": token}

    resp = requests.get(url, headers=headers, verify=False)
    if resp.status_code == 200:
        sites = resp.json().get('response', [])
        # print(sites[1])
        for site in sites:
            if site['siteNameHierarchy'] == site_name_hierarchy:
                return site["id"]
    print(f"[!] Site {site_name_hierarchy} not found")
    return None


if __name__ == "__main__":
    try:
        TOKEN = get_auth_token()
        # print(TOKEN)
        print("AUTH Successful")
    except Exception as e:
        print(f"[!] Authentication failed: {e}")
    
    site_id = get_site_id(TOKEN, TARGET_SITE)
    print(f"getting site_id {site_id}")



