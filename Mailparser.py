import json

from bs4 import BeautifulSoup

#table html


def parse_html_table(data):
    soup = BeautifulSoup(data, "html.parser")

    #get title
    title = soup.find("title").getText(strip=True)
    print(title)

    header=[]

    #Get headers of the mail
    for i in soup.find_all("th"):
        header.append(i.get_text(strip=True))

    print(header)

    #Get the table data

    dictionary=[]
    for rows in soup.find_all("tr"):
        values=[]
        for col in soup.find_all("td"):
            values.append(col.get_text(strip=True))
        dictionary.append(dict(zip(header,values)))
    print(dictionary)
    return dictionary

#parse_html_table(data)

#Parse html without table

def parse_html_template(data):
    soup = BeautifulSoup(data, "html.parser")

    #if br present then change the delimiter to /n
    for i in soup.find_all("br"):
        i.replace_with("\n")

    # need to parse it as dictionary so we need a delimiter
    dictionary={}
    for i in soup.find_all("tr"):
        c = i.find_all("td")
        if len(c) == 2:
            key=c[0].get_text(strip=True).rstrip(":")
            value=c[1].get_text(strip=True)
            dictionary[key]=value

    if not dictionary:
        for i in soup.get_text().splitlines():
            if ":" in i:
                key,value=i.split(":",1)
                dictionary[key.strip()]=value.strip()

    #store in a file
    with open("test.txt",'w')as f:
        json.dump(dictionary,f,indent=2)
        #f.write(str(dictionary))


    return dictionary,"test.txt"

#parse_html_template(data)

def parse_textfile(data):

    dictionary = {}
    parsed_data=[]
    data = data.splitlines()
    for i in data:
        line = i.strip()
        print(i)
        if not line or line.startswith("#") or "|" not in line:
            continue

        parsed_data.append({
            "Timestamp":line.split(":")[0],
            "Status":line.split(":")[1]
        })

        key, value = line.split("|", 1)
        if key.strip() and value.strip():
            dictionary[key.strip()] = value.strip()


    print(parsed_data)
    return dictionary
