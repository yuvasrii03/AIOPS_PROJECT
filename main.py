import gmail_fetcher
import processor
import os

token =""
fetch = gmail_fetcher.fetch_unread_emails(token, limit=5)
if __name__ == "__main__":
    #token = get_token()

    for i in fetch:
        if i["body"]:
            processor.process_file(content=i["body"],subject=i["subject"])
        else:
            for a in i["files"]:
                processor.process_file(filepath=a,subject=i["subject"])
