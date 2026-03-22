from urllib.error import URLError, HTTPError
from html.parser import HTMLParser
import urllib.request
import argparse
import re

content = r"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Document</title>
</head>
<body>
    <div style="text-align: center; padding-top: 50px;">
        CONTENT
    </div>
</body>
</html>
"""

url = r"https://github.com/GITHUBNAME?tab=stars"
links = []
LINK = r""
CONT = []

def write_to_file(filetype):
    if filetype == ".html":
        for l in links:
            CONT.append(
                r"""<div style="margin-bottom: 20px;"><a href="LINK">""".replace("LINK", l) + l.replace("https://github.com/", "") + r"</a><br></div>"
            )
        with open('github_stars' + filetype, "w", encoding="utf-8") as f:
            f.write(content.replace("CONTENT", "".join(CONT)))
    else:
        with open('github_stars' + filetype, "w", encoding="utf-8") as f:
            for l in links:
                f.write(str(l) + '\n')

class StarbaseHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.H = ""

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "a" and re.match(r'^\/[a-zA-Z0-9.\-\_]+\/[a-zA-Z0-9.\-\_]+$', attr['href']): # Regex Pattern: The repository name can only contain ASCII letters, digits, and the characters ., -, and _.
            self.links.append("https://github.com" + attr['href'])
        if tag == "a" and 'rel' in attr.keys():
            if 'btn BtnGroup-item' == attr['class'] and "?after=" in attr['href']:
                LINK = attr['href']
                self.H = LINK

if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog='Starbase',
                    description='Starbase - Pull your star list from GitHub',
                    epilog='Issues at https://github.com/BenSt099/Starbase')
    parser.add_argument("githubname", help="Your GitHub name.", type=str)
    parser.add_argument('-p', '--print', action='store_true', help="Prints all links.")
    parser.add_argument('-t', '--txt', action='store_true', help="Export to txt file.")
    parser.add_argument('-w', '--web', action='store_true', help="Export to html file.")
    args = parser.parse_args()

    LINK = url.replace("GITHUBNAME", args.githubname)

    while True:
        try:
            if LINK == "":
                break
            with urllib.request.urlopen(LINK) as response:
                html = response.read().decode('utf-8')
                parser = StarbaseHTMLParser()
                parser.feed(html)
                for l in parser.links:
                    links.append(l)
                LINK = parser.H
        except HTTPError as e:
            print('The server couldn\'t fulfill the request.')
            print('Error code: ', e.code)
        except URLError as e:
            print('Failed to reach a server.')
            print('Reason: ', e.reason)
    
    if args.print:
        for l in links:
            print(l)
    elif args.txt:
        write_to_file(".txt")
    elif args.web:
        write_to_file(".html")
