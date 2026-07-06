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
TARGET_SITE = "Global/AU/MEL/C01/AU_MEL_C01_FB001"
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

def get_cli_credential_id(token, username):
    url = f"{BASE_URL}/dna/intent/api/v1/global-credential?credentialSubType=CLI"
    headers = {"X-Auth-Token": token}

    resp = requests.get(url, headers=headers, verify=False)
    if resp.status_code == 200:
        creds = resp.json().get('response', [])
        print(creds)
        for cred in creds:
            if cred['username'] == username:
                return cred["id"]
    return None

def get_snmp_credential_id(token, description):
    url = f"{BASE_URL}/dna/intent/api/v1/global-credential?credentialSubType=SNMPV2_READ_COMMUNITY"
    headers = {"X-Auth-Token": token}

    resp = requests.get(url, headers=headers, verify=False)
    if resp.status_code == 200:
        creds = resp.json().get('response', [])
        print(creds)
        for cred in creds:
            if cred.get('description') == description:
                return cred["id"]
    return None


def create_cli_credential_id(token, username, password):
    url = f"{BASE_URL}/dna/intent/api/v1/global-credential/cli"
    headers = {"X-Auth-Token": token, "Content-Type" : "application/json"}

    payload = [{
        "username" : username,
        "password" : password,
        "description" : "Created via Pythin script"
    }]

    print(f"[-] Creating Global CLI Credential for user {username}")

    resp = requests.post(url, headers=headers, json= payload, verify=False)
    if resp.status_code == 202:
        print(f"    [Success] CLI creation task started")
        time.sleep(3)
        return get_cli_credential_id(token, username)
    else:
        print(f"    [FAIL] Failed to create CLI credential")
        return None

def create_snmp_credential(token, ro, description):
    url = f"{BASE_URL}/dna/intent/api/v1/global-credential/snmpv2-read-community"
    headers = {"X-Auth-Token": token, "Content-Type" : "application/json"}

    payload = [{
        "description" : description,
        "comments" : "Created via Python",
        "readCommunity" : ro
    }]

    print(f"[-] Creating Global snmpv2 Credential for user {description}")

    resp = requests.post(url, headers=headers, json= payload, verify=False)
    if resp.status_code == 202:
        print(f"    [Success] SNMP creation task started")
        time.sleep(3)
        return get_snmp_credential_id(token, description)
    else:
        print(f"    [FAIL] Failed to create CLI credential")
        return None

def assign_cred_to_site(token, site_id, cli_id, snmp_id):

    url = f"{BASE_URL}/dna/intent/api/v1/credential-to-site/{site_id}"
    headers = {"X-Auth-Token": token, "Content-Type" : "application/json"}

    payload = {}

    if cli_id:
        payload["cliId"] = cli_id
    if snmp_id:
        payload["snmpV2ReadId"] = snmp_id
    
    if not payload:
        print("[!] No IDs Provided to assign")
        return
    
    print(f"[-] Assigning Credentials to Site ID {site_id}")
    print(f"    [CLI_ID] {cli_id} | [SNMP_ID] {snmp_id} | [STATUS] Assignment task accepted")

    resp = requests.post(url, headers=headers, json=payload, verify= False)

    if resp.status_code == 202:
        print(f"    [SUCCESS] Assignment task accepted")
    else:
        print(f"    [FAIL] Assignment failed: {resp.text}")

if __name__ == "__main__":
    try:
        TOKEN = get_auth_token()
        # print(TOKEN)
        print("AUTH Successful")
    except Exception as e:
        print(f"[!] Authentication failed: {e}")
    
    site_id = get_site_id(TOKEN, TARGET_SITE)
    print(f"getting site_id {site_id}")

    if site_id:
        cli_id = get_cli_credential_id(TOKEN, CLI_USER)
        print(cli_id)
        if not cli_id:
            cli_id = create_cli_credential_id(TOKEN, CLI_USER, CLI_PASS)
        else:
            print(f"[-] CLI Credentials {CLI_USER} already exists ID: {cli_id}")

        snmp_id = get_snmp_credential_id(TOKEN, SNMP_DES)
        print(snmp_id)
        if not snmp_id:
            snmp_id = create_snmp_credential(TOKEN, SNMP_RO, SNMP_DES)
        else:
            print(f"[-] SNMP Credentials {SNMP_DES} already exists ID: {snmp_id}")
        
        if cli_id or snmp_id:
            assign_cred_to_site(TOKEN, site_id, cli_id, snmp_id)
    else:
        print("[!] stopping script as site ID was not found")




