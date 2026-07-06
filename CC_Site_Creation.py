import requests
from requests.auth import HTTPBasicAuth
import yaml

import urllib3
urllib3.disable_warnings()

BASE_URL = "https://10.10.20.185"
AUTH_URL = "/dna/system/api/v1/auth/token"
USERNAME = "administrator"
PASSWORD = "Cisco1234!"

def get_auth_token():
    response = requests.post(BASE_URL + AUTH_URL, auth=HTTPBasicAuth(USERNAME, PASSWORD), verify=False)
    response.raise_for_status()
    return response.json()["Token"]

def load_sites_data(filename="area.yml"):
    #Reads yaml file to get the area details
    with open(filename, "r") as f:
        return yaml.safe_load(f)

def create_area(token, area_name, parent_name):
    url = f"{BASE_URL}/dna/intent/api/v1/site"
    headers = {"X-Auth-Token": token, "Content-Type": "application/json"}

    payload = {
        "type": "area",
        "site": {
            "area" : {
                "name" : area_name,
                "parentName" : parent_name
            }
        }
    }

    print(f"[-] Creating Area {area_name} under {parent_name}")
    try:
        response = requests.post(url, headers=headers, json=payload, verify=False)
        if response.status_code == 202:
            print(f"[SUCCESS] Server accepted request for Area : {area_name}")
            return True
        else:
            print(f"[FAIL] status {response.status_code} : {response.json()}")
            return False
    except Exception as e:
        print(f"[Error] {e}")
        return False

def create_building(token, building_data, parent_path):
    url = f"{BASE_URL}/dna/intent/api/v1/site"
    headers = {"X-Auth-Token": token, "Content-Type": "application/json"}

    building_name = building_data["name"]

    payload = {
        "type" : "building",
        "site" : {
            "building" : {
                "name" : building_name,
                "parentName" : parent_path,
                "address" : building_data["address"],
                "latitude" : building_data["latitude"],
                "longitude" : building_data["longitude"] 
            }
        }
    }

    print(f" [-] creating building {building_name} under {parent_path}...")
    try:
        response = requests.post(url, headers=headers, json=payload, verify=False)
        if response.status_code == 202:
            print(f"[SUCCESS] Server accepted request for Building : {building_name}")
            return True
        else:
            print(f"[FAIL] status {response.status_code} : {response.json()}")
            return False
    except Exception as e:
        print(f"[Error] {e}")
        return False
    

# headers = {"X-Auth-Token": TOKEN, "Content-Type": "application/json"}

# SITE_URL = "/dna/intent/api/v1/site?name=Global/EU"
# response = requests.get(BASE_URL + SITE_URL, headers=headers, verify=False)
# print(response.json())

if __name__ == "__main__":
    try:
        TOKEN = get_auth_token()
        print(TOKEN)
        print("AUTH Successful")
    except Exception as e:
        print(f"[!] Authentication failed: {e}")
    
    data = load_sites_data()
    if "sites" in data:
        for site in data["sites"]:
            print(site)
            site_name = site["name"]
            parent_name = site.get("parentName")
            area_hierarchy = f"{parent_name}/{site_name}"

            create_area(TOKEN, site_name, parent_name)

            if "buildings" in site:
                for building in site["buildings"]:
                    create_building(TOKEN, building, area_hierarchy)
            else:
                print(f" [INFO] No buildings for {site_name}")
            print("-" * 40)
    else:
        print("[!] No sites found in yaml file")




