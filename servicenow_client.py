import json
import os
from pathlib import Path
import requests
from dotenv import load_dotenv
from json2html import Json2Html

load_dotenv(Path(__file__).resolve().parent / ".env")

URL = os.getenv("SERVICENOW_URL")
USER = os.getenv("SERVICENOW_USER")
PASSWORD = os.getenv("SERVICENOW_PASSWORD")

def Create_Incident(parsed_data, attachment, filepath=None,subject=None):


    api_url=f"{URL}/api/now/table/incident"
    html_data= Json2Html().convert(json=parsed_data)
    payload={
        "description":f"{subject}",
        "short_description":f"Please find the status of the data /n {json.dumps(parsed_data)}",
        "severity":1,
        "urgency":1,
        "work_notes":f"[code]{html_data}[/code]"
    }

    response=requests.post(api_url,auth=(USER,PASSWORD),json=payload,timeout=30)

    if response.status_code in (200,201):
        result=response.json()["result"]
        ticketid=result["number"]
        sys_id=result["sys_id"]

        if attachment and filepath and os.path.exists(filepath):
            upload_attachment(filepath,sys_id)

        return ticketid,sys_id
    raise RuntimeError(
      f"Failed to create incident: {response.status_code} {response.text}"
    )


def Update_Incident(parsed_data,sys_id,attachment, filepath=None):
    api_url = f"{URL}/api/now/table/incident/{sys_id}"
    html_data = Json2Html().convert(json=parsed_data)
    payload = {
        "work_notes": f"[code]{html_data}[/code]"
    }

    response = requests.patch(api_url, auth=(USER, PASSWORD), json=payload, timeout=30)

    if response.status_code in (200, 201):
        result = response.json()["result"]
        ticketid = result["number"]

        if attachment and filepath and os.path.exists(filepath):
            upload_attachment(filepath, sys_id)

        return f"Ticket got updated to Incident: {ticketid}"
    return f"Error Occurred in updating the ticket {response.status_code} {response.text}"

def Close_Incident(sys_id):
    api_url = f"{URL}/api/now/table/incident/{sys_id}"

    payload = {
        "caller_id": "System Administrator",
        "assigned_to": "admin",
        "close_code": "Resolved- Fixed by Caller",
        "close_notes": "closed after 15 minutes",
        "state": 6
    }

    response = requests.patch(api_url, auth=(USER, PASSWORD), json=payload, timeout=30)

    if response.status_code in (200, 201):
        result = response.json()["result"]
        ticketid = result["number"]
        return f"Ticket got closed in Incident: {ticketid}"
    return "Error Occurred in closing the ticket"


def Check_Open_Incident(subject):
    api_url = f"{URL}/api/now/table/incident"

    params = {
        "sysparm_query": f"description={subject}^stateNOT IN6,7",
        "sysparm_limit": 1,
    }

    response = requests.get(api_url, auth=(USER, PASSWORD), params=params, timeout=30)

    if response.status_code in (200, 201):
        for r in response.json()["result"]:
            return [(r["sys_id"], r["number"])]
    return "No Open tickets"

def upload_attachment(filepath,sys_id):
    api_url = f"{URL}/api/now/attachment/upload"

    with open(filepath,'rb')as f:
        requests.post(
            api_url,
            auth=(USER, PASSWORD),
            data={"table_name": "incident", "table_sys_id": sys_id},
            files={"uploadFile": (os.path.basename(filepath), f)},
            timeout=30
        )
    print(f"Attached file: {os.path.basename(filepath)}")