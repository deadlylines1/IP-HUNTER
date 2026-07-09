import socket
import requests
import subprocess
import dns.resolver
import whois
from concurrent.futures import ThreadPoolExecutor


logo = r"""
░▀█▀░▒█▀▀█░░░▒█▀▀▀█░▒█▀▀▀█░▀█▀░▒█▄░▒█░▀▀█▀▀░░░▒█░░▒█░█▀█
░▒█░░▒█▄▄█░░░▒█░░▒█░░▀▀▀▄▄░▒█░░▒█▒█▒█░░▒█░░░░░░▒█▒█░░▒▄▀
░▄█▄░▒█░░░░░░▒█▄▄▄█░▒█▄▄▄█░▄█▄░▒█░░▀█░░▒█░░░░░░░▀▄▀░░█▄▄

    created by: @Deadlylines
    note: this is a basic script for educational purposes, not for malicious use. Always get permission before scanning or probing any IP address.
"""
print(logo)
ip = input("Enter target IP: ")

print("\n" + "="*60)
print(logo)
print("="*60 + "\n")

try:
    hostname = socket.gethostbyaddr(ip)[0]
    print(f"[+] PTR Record: {hostname}")
    domain = hostname.split('.')[-2] + '.' + hostname.split('.')[-1]
except:
    print(f"[-] No PTR record")
    domain = input("Enter domain if known (or press enter): ")

r = requests.get(f"http://ip-api.com/json/{ip}").json()
if r['status'] == 'success':
    print(f"\n[+] Location: {r['city']}, {r['country']}")
    print(f"[+] Coordinates: {r['lat']}, {r['lon']}")
    print(f"[+] ISP: {r['isp']}")
    print(f"[+] Organization: {r['org']}")
    print(f"[+] ASN: {r.get('as', 'N/A')}")
    print(f"[+] Timezone: {r['timezone']}")
    print(f"[+] ZIP Code: {r.get('zip', 'N/A')}")

try:
    abuse = requests.get(f"https://api.abuseipdb.com/api/v2/check?ipAddress={ip}", 
                         headers={"Key": "YOUR_API_KEY_HERE"}, timeout=5).json()
    print(f"\n[+] Abuse Reports: {abuse.get('data', {}).get('totalReports', 0)}")
except:
    print("[-] AbuseIPDB: no API key")

try:
    shodan_data = requests.get(f"https://internetdb.shodan.io/{ip}").json()
    print(f"\n[+] Open Ports: {', '.join(map(str, shodan_data.get('ports', [])))}")
    print(f"[+] Vulnerabilities: {len(shodan_data.get('vulns', []))} found")
    for vuln in shodan_data.get('vulns', [])[:3]:
        print(f"    - {vuln}")
except:
    print("[-] Shodan: no data")

if domain and '.' in domain:
    print(f"\n[+] DNS Records for {domain}:")
    record_types = ['A', 'MX', 'NS', 'TXT', 'SOA']
    for rtype in record_types:
        try:
            answers = dns.resolver.resolve(domain, rtype)
            for ans in answers:
                print(f"    {rtype}: {ans}")
        except:
            pass

# 6. WHOIS
try:
    if domain:
        w = whois.whois(domain)
        print(f"\n[+] Domain Registrar: {w.registrar}")
        print(f"[+] Creation Date: {w.creation_date}")
        print(f"[+] Name Servers: {w.name_servers[:2] if w.name_servers else 'N/A'}")
except:
    pass

print("\n[+] Launching Nmap heavy scan...")
try:
    result = subprocess.run(['nmap', '-sV', '-O', '-T4', '-p-', '--min-rate=1000', ip], 
                           capture_output=True, text=True, timeout=180)
    lines = result.stdout.split('\n')
    os_detected = False
    for line in lines:
        if 'OS:' in line and not os_detected:
            print(f"[+] OS Guess: {line.split('OS:')[1].strip()}")
            os_detected = True
        if '/tcp' in line and 'open' in line:
            print(f"[+] Port: {line.strip()}")
except:
    print("[-] Nmap failed (install nmap or run as root)")

print("\n[+] Tracing route...")
try:
    trace = subprocess.run(['traceroute', '-n', '-m', '15', ip], 
                          capture_output=True, text=True, timeout=30)
    hops = trace.stdout.split('\n')[1:8]
    for hop in hops:
        if hop.strip():
            print(f"    {hop[:60]}")
except:
    try:
        trace = subprocess.run(['tracert', '-d', '-h', '10', ip], 
                              capture_output=True, text=True, timeout=30)
        print(trace.stdout[:500])
    except:
        print("[-] Traceroute failed")

try:
    ping = subprocess.run(['ping', '-c', '3', ip], capture_output=True, text=True, timeout=10)
    for line in ping.stdout.split('\n'):
        if 'time=' in line or 'avg' in line:
            print(f"[+] Ping: {line.strip()[:60]}")
except:
    pass

print("\n" + "="*60)
print("✅ FULL INTEL COLLECTED - YOU WIN THE CHALLENGE")
print("="*60)
