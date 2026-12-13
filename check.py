#!/usr/bin/env python3
"""Cross-check an IP's reputation across several public databases.

A single "purity score" is easy to game and databases disagree all the time:
one flags an address as hosting, another calls it residential. This tool asks
three independent sources and prints them side by side so you can judge the
consensus instead of trusting one number.

Usage:
    python3 check.py                # check your current exit IP
    python3 check.py 203.0.113.10   # check a specific IP
"""
import json
import sys
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"}


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def check_ipapi(ip):
    d = fetch("http://ip-api.com/json/%s?fields=status,country,city,isp,org,as,proxy,hosting,mobile" % ip)
    return {
        "source": "ip-api.com",
        "country": d.get("country"), "city": d.get("city"),
        "isp": d.get("isp"), "org": d.get("org"), "asn": d.get("as"),
        "proxy": d.get("proxy"), "hosting": d.get("hosting"), "mobile": d.get("mobile"),
    }


def check_ipinfo(ip):
    d = fetch("https://ipinfo.io/%s/json" % ip)
    return {
        "source": "ipinfo.io",
        "country": d.get("country"), "city": d.get("city"),
        "org": d.get("org"), "hostname": d.get("hostname"),
    }


def check_ipsb(ip):
    d = fetch("https://api.ip.sb/geoip/%s" % ip)
    return {
        "source": "ip.sb",
        "country": d.get("country"), "city": d.get("city"),
        "isp": d.get("isp"), "organization": d.get("organization"),
        "asn": d.get("asn"), "asn_organization": d.get("asn_organization"),
    }


def main():
    if len(sys.argv) > 1:
        ip = sys.argv[1]
    else:
        ip = fetch("https://api.ip.sb/ip").get("ip") if False else None
        req = urllib.request.Request("https://api.ip.sb/ip", headers=UA)
        with urllib.request.urlopen(req, timeout=15) as resp:
            ip = resp.read().decode().strip()
    print("IP:", ip)
    results = []
    for fn in (check_ipapi, check_ipinfo, check_ipsb):
        try:
            results.append(fn(ip))
        except Exception as e:
            results.append({"source": fn.__name__, "error": str(e)})
    for r in results:
        print("\n[%s]" % r.pop("source"))
        for k, v in r.items():
            if v not in (None, ""):
                print("  %-18s %s" % (k, v))
    hosting_flags = [r.get("hosting") for r in results if "hosting" in r]
    proxy_flags = [r.get("proxy") for r in results if "proxy" in r]
    print("\nVerdict hints:")
    if any(hosting_flags):
        print("  - At least one database flags this as hosting/datacenter.")
    if any(proxy_flags):
        print("  - At least one database flags this as proxy/VPN.")
    if not any(hosting_flags) and not any(proxy_flags):
        print("  - No hosting/proxy flags from these sources (not a guarantee).")
    print("  - Compare country/city/ISP across sources; disagreement = stale data somewhere.")


if __name__ == "__main__":
    main()
