import re
import requests
from bs4 import BeautifulSoup


def scan_url(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Raise HTTPError for bad responses (4xx and 5xx)
    except requests.exceptions.RequestException as e:
        return {'error': f"Request failed: {e}"}

    soup = BeautifulSoup(response.content, 'html.parser')

    results = {
        'csrf': check_csrf(soup),
        'sql_injection': check_sql_injection(url),
        'xss': check_xss(url),
        'broken_access_control': check_broken_access_control(url),
    }
    return results

def check_csrf(soup):
    forms = soup.find_all('form')
    for form in forms:
        if not form.find('input', {'type': 'hidden', 'name': re.compile('csrf', re.IGNORECASE)}):
            return True
    return False

def check_sql_injection(url):
    payloads = [
            "' OR '1'='1", "' OR '1'='1' --", "' OR ''='", 
            '" OR "1"="1', '" OR ""="', '1 OR 1=1', 
            "admin' --", "admin' #", "admin'/*", 
            "admin' or '1'='1"
    ]
    for payload in payloads:
        try:
            response = requests.get(url, params={'q': payload}, timeout=10)
            if any(error in response.text for error in [
                "You have an error in your SQL syntax", "Warning: mysql_", "Unclosed quotation mark",
                "quoted string not properly terminated", "SQLSTATE[HY000]"
            ]):
                return True
        except requests.exceptions.RequestException:
            continue
    return False

def check_xss(url):
    payloads = [
       "<script>alert('XSS')</script>", 
        "<img src=x onerror=alert('XSS')>", 
        "<svg onload=alert('XSS')>", 
        "<body onload=alert('XSS')>", 
        "<input onfocus=alert('XSS') autofocus>", 
        "<details open ontoggle=alert('XSS')>", 
        "<a href=javascript:alert('XSS')>Click me</a>"
    ]
    for payload in payloads:
        try:
            response = requests.get(url, params={'q': payload}, timeout=10)
            if payload in response.text:
                return True
        except requests.exceptions.RequestException:
            continue
    return False

def check_broken_access_control(url):
    try:
        response = requests.get(url + '/admin', timeout=10)
        if response.status_code == 200:
            return True
    except requests.exceptions.RequestException:
        pass
    return False
