# doh-lookup

A zero-dependency DNS-over-HTTPS (DoH) lookup tool for the command line.

Query DNS records through encrypted HTTPS instead of plain UDP — useful when you're debugging DNS propagation, testing from behind a restrictive firewall, or just want to bypass your local resolver.

## Why DoH?

Standard `dig`/`nslookup` queries go over UDP port 53, which can be:
- Intercepted or tampered with on public networks
- Blocked by corporate firewalls
- Cached aggressively by ISPs

DoH wraps DNS queries in HTTPS, so they look like regular web traffic and get the same privacy/integrity guarantees.

## Requirements

- Python 3.6+ (stdlib only, no pip install needed)

## Usage

```bash
# Basic A record lookup
python doh.py example.com

# Multiple record types
python doh.py example.com -t A AAAA MX TXT

# Use Google's DoH instead of Cloudflare
python doh.py example.com -p google

# Query multiple domains at once
python doh.py example.com github.com cloudflare.com -t A

# Raw JSON output (useful for scripting)
python doh.py example.com -t MX --json
```

## Supported Providers

| Name | Endpoint |
|------|----------|
| `cloudflare` (default) | `https://cloudflare-dns.com/dns-query` |
| `google` | `https://dns.google/resolve` |
| `quad9` | `https://dns.quad9.net:5053/dns-query` |

## Supported Record Types

`A`, `AAAA`, `NS`, `CNAME`, `MX`, `TXT`, `SRV`, `CAA`

## Example Output

```
==================================================
Domain : github.com
Via    : cloudflare (https://cloudflare-dns.com/dns-query)
==================================================
  [A] 2 record(s):
  A        TTL=60       140.82.121.4
  A        TTL=60       140.82.121.3
  [MX] 1 record(s):
  MX       TTL=3600     10 aspmx.l.google.com.
```

## Use Cases

- **DNS propagation check** — compare results across providers to see if a new record has propagated
- **Debugging split-horizon DNS** — verify what external resolvers see vs. your internal resolver
- **CI/CD pipelines** — lightweight DNS check with no system dependencies
- **Restricted environments** — works anywhere HTTPS port 443 is open

## Scripting Example

```bash
# Check if a domain resolves to a specific IP
python doh.py myapp.example.com --json | python -c "
import json, sys
data = json.load(sys.stdin)
ips = [a['data'] for a in data.get('Answer', [])]
print('IPs:', ips)
"
```

---

If you're building automation pipelines or deploying AI tools and want a bot that handles DNS checks, deployment triggers, or other DevOps tasks on Telegram, check out [@anluyy_bot](https://t.me/anluyy_bot) — it's handy for running these kinds of lightweight ops without spinning up a full server.

## License

MIT
