import requests
from requests.auth import HTTPBasicAuth
import yaml
import time
from datetime import datetime
import json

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
TARGET_SITE = "Global/AU/MEL/C01/AU_MEL_C01_FB001"
CLI_ID = "ccc88261-9db0-40ab-90a8-e660c8b4ae8a"
SNMP_ID = "5196dfd1-9fc7-49ae-89d1-dc947724a7d6"
SITE_ID = "83ec86bf-1419-446d-812e-ec4c24b15d7f"
DISCOVERY_IP_RANGE = "10.10.20.175-10.10.20.178"

def get_auth_token():
    response = requests.post(BASE_URL + AUTH_URL, auth=HTTPBasicAuth(USERNAME, PASSWORD), verify=False)
    response.raise_for_status()
    return response.json()["Token"]

def run_discovery(token, cli_id, snmp_id):
    url = f"{BASE_URL}/dna/intent/api/v1/discovery"
    headers = {"X-Auth-Token" : token, "Content-Type": "application/json"}

    job_name = f"Python_Auto_Discovery_{datetime.now().strftime('%d%m%Y_%H%M%S')}"

    payload = {
        "name" : job_name,
        "discoveryType" : "RANGE",
        "ipAddressList" : DISCOVERY_IP_RANGE,
        "protocolOrder" : "ssh",
        "globalCredentialIDList" : [cli_id, snmp_id]

    }

    print(f"[-] Starting Discovery {job_name} on range {DISCOVERY_IP_RANGE}...")
    resp = requests.post(url, headers=headers, json=payload, verify=False)

    if resp.status_code == 202:
        resp_json = resp.json()["response"]
        task_id = resp_json["taskId"]
        print(f"    [SUCCESS] Job Started: Task ID {task_id}")
        return task_id
    else:
        print(f"    [FAIL] Error: {resp.text}")
        return None
    
def wait_for_task(token, task_id, timeout=300):
    url = f"{BASE_URL}/dna/intent/api/v1/task/{task_id}"
    headers = {"X-Auth-Token" : token}

    start_time = time.time()
    print(f"[-] Waiting for task {task_id} to complete...", end="", flush=True)

    while time.time() - start_time < timeout:
        resp = requests.get(url, headers=headers, verify=False)
        task_data = resp.json().get("response", {})

        if "endTime" in task_data:
            print("DONE")
            return task_data
        
        print(".", end="", flush=True)
        time.sleep(5)
    
    print("Timeout")
    return None

def get_devices_from_discovery(token, discovery_id):
    url = f"{BASE_URL}/dna/intent/api/v1/discovery/{discovery_id}/network-device"
    headers = {"X-Auth-Token" : token}

    resp = requests.get(url, headers=headers, verify=False)
    print("[-] Fetching devices from discovery")
    # print(resp.text)
    if resp.status_code == 200:
        return resp.json().get("response", [])
    return []


def assign_devices_site(token, site_id, target_ips):
    url = f"{BASE_URL}/dna/intent/api/v1/assign-device-to-site/{site_id}/device"
    headers = {"X-Auth-Token" : token, "Content-Type": "application/json"}

    payload = {"device" : [{"ip" : ip} for ip in target_ips]}

    print(f"[-] assigning {len(target_ips)} devices to site: {site_id}")
    resp = requests.post(url, headers=headers, json=payload, verify=False)
    print(resp.text)

    if resp.status_code == 202:
        print(f"    [SUCCESS] Assigment task submitted successfully")
        task_id = resp.json()["executionId"]
    else:
        print(f"    [FAIL] assignment failed {resp.text}")



if __name__ == "__main__":
    try:
        TOKEN = get_auth_token()
        # print(TOKEN)
        print("AUTH Successful")
    except Exception as e:
        print(f"[!] Authentication failed: {e}")
    
    cli = CLI_ID
    snmp = SNMP_ID
    site_id = SITE_ID
    
    if cli and snmp and site_id:
        task_id = run_discovery(TOKEN, cli, snmp)
        print(f"TASK ID: {task_id}")

        if task_id:
            task_result = wait_for_task(TOKEN, task_id)

            if task_result and not task_result.get("isError"):
                print("Task Result: ")
                print(type(task_result))

                discovery_id = json.loads(task_result["data"])["discoveryId"]
                discovered_devices = get_devices_from_discovery(TOKEN, discovery_id)
                print(f"Discovered device:") 
                print(f"{discovered_devices}")

                target_ips = [d["managementIpAddress"] for d in discovered_devices]

                if target_ips:
                    print(f"[-] Discovery found {len(target_ips)} devices : {target_ips}")

                    assign_devices_site(TOKEN, site_id, target_ips)
                else:
                    print(f"[!] No device found in the discovery run")
        else:
            print(f"[!] Discover task failed or timed out")




