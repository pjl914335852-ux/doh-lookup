#!/usr/bin/env python3
"""
doh-lookup: DNS-over-HTTPS query tool
Query DNS records via DoH providers without touching system DNS.
"""

import sys
import json
import argparse
import urllib.request
import urllib.parse
import urllib.error

PROVIDERS = {
    "cloudflare": "https://cloudflare-dns.com/dns-query",
    "google":     "https://dns.google/resolve",
    "quad9":      "https://dns.quad9.net:5053/dns-query",
}

RECORD_TYPES = {
    "A": 1, "NS": 2, "CNAME": 5, "MX": 15,
    "TXT": 16, "AAAA": 28, "SRV": 33, "CAA": 257,
}

def query_doh(domain: str, rtype: str, provider_url: str) -> dict:
    params = urllib.parse.urlencode({"name": domain, "type": rtype})
    url = f"{provider_url}?{params}"
    req = urllib.request.Request(
        url,
        headers={"Accept": "application/dns-json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}: {e.reason}"}
    except Exception as e:
        return {"error": str(e)}

def format_answer(answer: dict) -> str:
    rtype_map = {v: k for k, v in RECORD_TYPES.items()}
    rtype_name = rtype_map.get(answer.get("type", 0), str(answer.get("type", "?")))
    ttl  = answer.get("TTL", "?")
    data = answer.get("data", "?")
    return f"  {rtype_name:<8} TTL={ttl:<8} {data}"

def run(args):
    provider_url = PROVIDERS.get(args.provider)
    if not provider_url:
        print(f"Unknown provider '{args.provider}'. Choose: {', '.join(PROVIDERS)}")
        sys.exit(1)

    domains = args.domain
    rtypes  = [t.upper() for t in args.type]

    for domain in domains:
        print(f"\n{'='*50}")
        print(f"Domain : {domain}")
        print(f"Via    : {args.provider} ({provider_url})")
        print(f"{'='*50}")
        for rtype in rtypes:
            result = query_doh(domain, rtype, provider_url)
            if "error" in result:
                print(f"  [{rtype}] Error: {result['error']}")
                continue
            status = result.get("Status", -1)
            if status != 0:
                status_names = {1:"FORMERR",2:"SERVFAIL",3:"NXDOMAIN",5:"REFUSED"}
                print(f"  [{rtype}] DNS error: {status_names.get(status, f'status={status}')}")
                continue
            answers = result.get("Answer", [])
            if not answers:
                print(f"  [{rtype}] No records found")
            else:
                print(f"  [{rtype}] {len(answers)} record(s):")
                for ans in answers:
                    print(format_answer(ans))

def main():
    parser = argparse.ArgumentParser(
        description="Query DNS records via DNS-over-HTTPS (DoH)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python doh.py example.com
  python doh.py example.com -t A AAAA MX
  python doh.py example.com -p google
  python doh.py example.com github.com -t A -p cloudflare
        """,
    )
    parser.add_argument("domain", nargs="+", help="Domain(s) to query")
    parser.add_argument(
        "-t", "--type", nargs="+", default=["A"],
        metavar="TYPE",
        help=f"Record type(s): {', '.join(RECORD_TYPES)}. Default: A",
    )
    parser.add_argument(
        "-p", "--provider", default="cloudflare",
        choices=list(PROVIDERS.keys()),
        help="DoH provider. Default: cloudflare",
    )
    parser.add_argument(
        "--json", action="store_true",
        help="Output raw JSON response",
    )
    args = parser.parse_args()

    if args.json:
        for domain in args.domain:
            for rtype in args.type:
                result = query_doh(domain, rtype.upper(), PROVIDERS[args.provider])
                print(json.dumps(result, indent=2))
        return

    run(args)

if __name__ == "__main__":
    main()
