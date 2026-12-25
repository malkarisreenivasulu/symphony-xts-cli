# Broker configuration

## Choose the right API

This project speaks Symphony XTS. Jainam is one possible broker deployment; generic Symphony API examples are not your production server. Interactive and Marketdata services use separate URLs, sessions and entitlements. Some brokers use apimarketdata, others apibinarymarketdata. Supply the exact full prefix issued by your broker. A dealer account may need XTS_CLIENT_ID; an investor account normally omits it.

## Required and optional variables

`.env.example` documents names with empty credentials. The CLI reads environment variables only and **does not automatically load `.env` files**. This avoids accidentally importing existing KuberaOS or cron credentials. Do not paste real values into commands that are saved in shell history.

```dotenv
# Full broker-issued URLs INCLUDING their service prefix; no guessed production host.
XTS_INTERACTIVE_URL=https://your-broker.example/interactive
XTS_MARKETDATA_URL=https://your-broker.example/apimarketdata
# Some deployments use /apibinarymarketdata instead. Use the URL issued to you.
XTS_INTERACTIVE_TOKEN=
XTS_MARKETDATA_TOKEN=
# Optional, only where the broker/account type requires it:
XTS_CLIENT_ID=
```

To enter an existing session without echoing it, run this small launcher from an installed environment:

```python
import getpass
import os
from symphony_xts_cli.cli import main

os.environ["XTS_INTERACTIVE_URL"] = input("Interactive service URL: ").strip()
os.environ["XTS_MARKETDATA_URL"] = input("Marketdata service URL: ").strip()
os.environ["XTS_INTERACTIVE_TOKEN"] = getpass.getpass("Interactive token: ")
os.environ["XTS_MARKETDATA_TOKEN"] = getpass.getpass("Marketdata token: ")
raise SystemExit(main([]))
```

The values exist only in that process and its children. For scripted shell usage, provision environment variables through your own local session manager. Never share a real session in an issue or screenshot.

## Session provisioning

Use your broker’s approved XTS login/SSO flow outside this CLI. Retail SSO and direct app-key login are different deployment choices; this release deliberately does not assume one. Interactive and marketdata tokens must each match their issued service. Check the broker’s session-expiry policy and renew externally. This CLI does not revoke, refresh or persist sessions.

## Verify in order

1. Run `symphony-xts-cli --demo doctor` to verify installation without a broker.
2. Set the environment variables for your own approved account.
3. Run `symphony-xts-cli doctor`. It checks presence, not validity, expiry, URL reachability or permissions.
4. Run `symphony-xts-cli --json profile` to test a single read-only account endpoint.
5. Resolve an instrument with search, then request a quote using its exact numeric exchange and ID.

Only commands that need a specific service require its variables; for example, XTS account reads can work without a marketdata token even if the full doctor check is incomplete.

## Local contract search

XTS search uses the remote /search/instruments endpoint. No local master download is required.

## Transport behavior

HTTPS certificate verification remains enabled. URLs with embedded credentials or fragments are rejected. Redirects are not followed. Requests have a 15-second timeout and are not automatically retried. Environment proxy settings are ignored to avoid unintentionally routing broker tokens through a proxy; enterprise proxy support is not implemented. No network request runs on TUI startup, doctor, capabilities, demo or order-preview.
