import json

from email_sender import send_mail
import Mailparser
import servicenow_client

#path = "C:\\Users\\baska\\PycharmProjects\\AWS Billing_EmailIntegrations\\Emaisample2.html"
#subject = "test ticket"

def process_file(content=None,filepath=None,subject=None):
    if not content and filepath:
        with open(filepath,"r")as f:
           content = f.read()

    lower_content = content.lower()

    if "<html" in lower_content or "<body" in lower_content or "<table" in lower_content:
        if "<table>" in lower_content and "<th>" in lower_content:
            parsed_data = Mailparser.parse_html_table(content)
            attachment=False
            content_type= "table"
        else:
            parsed_data,filepath = Mailparser.parse_html_template(content)
            attachment = True
            content_type = "table"

    elif "<br" in lower_content:
        parsed_data, filepath = Mailparser.parse_html_template(content)
        attachment = True
        content_type = "table"

    else:
        parsed_data = Mailparser.parse_textfile(content)
        attachment = False
        content_type = "text"

    try:
        send_mail(parsed_data, attachment, content_type, filepath)
        print("1. send_mail finished")
    except Exception as exc:
        print(f"1. send_mail failed: {exc}")

    # 1. Check if Prometheus says [RESOLVED] and remove prefixes so subjects match
    is_resolved = "[RESOLVED]" in subject
    clean_subject = (
        subject.replace("[RESOLVED]", "").replace("[FIRING:1]", "").strip()
    )

    print(f"2. Checking ServiceNow for subject={clean_subject!r}")

    open_Incident = servicenow_client.Check_Open_Incident(clean_subject)

    print(f"3. Check_Open_Incident returned: {open_Incident!r}")

    if is_resolved:
        if open_Incident != "No Open tickets":
            for sys_id, number in open_Incident:
                return servicenow_client.Close_Incident(sys_id)
        return "No open ticket to close"

    elif open_Incident == "No Open tickets":
        create_incident = servicenow_client.Create_Incident(parsed_data, attachment, filepath,clean_subject)
        print(create_incident)
    else:
        for sys_id, number in open_Incident:
            update_incident = servicenow_client.Update_Incident(parsed_data, sys_id, attachment, filepath)
            return(update_incident)

#process_file(content=None, filepath=path, subject=subject)