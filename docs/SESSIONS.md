# Broker sessions: obtain, enter and renew

[First-run guide](START_HERE.md) · [Configuration](CONFIGURATION.md) · [Troubleshooting](TROUBLESHOOTING.md)

## First, distinguish setup from sign-in

Installing the package makes its commands available. Activating `.venv` selects Python. Creating a broker API application gives you app credentials. None of these steps, by itself, gives this CLI a currently valid account session.

**This release imports sessions; it does not generate or renew them.** `scripts/session.py` is a private entry helper for a session you already obtained. It does not ask for your broker password, open a login browser, exchange an authorization code or create a callback server. If you only have app keys, complete your broker's approved session flow before using the helper.

## 1. Choose the service you need

| Task | Service | Values needed by the CLI |
| --- | --- | --- |
| Profile, funds, holdings, positions, order/trade books | Interactive | `XTS_INTERACTIVE_URL`, `XTS_INTERACTIVE_TOKEN` |
| Instrument search, quotes, depth, history | Marketdata | `XTS_MARKETDATA_URL`, `XTS_MARKETDATA_TOKEN` |
| Everything above | Both, authenticated separately | Both pairs |

Obtain each full service URL from your broker. Interactive commonly has an `/interactive` prefix; Marketdata may use `/apimarketdata` or `/apibinarymarketdata`. A documentation URL, a trading-webpage URL and a REST service URL are not necessarily interchangeable.

## 2. Obtain the matching session through your broker

Use the [Symphony Interactive documentation](https://developers.symphonyfintech.in/doc/interactive/) and your broker's approved dashboard/SDK instructions. Deployment-specific approval, redirect URLs and authentication factors are controlled by the broker. The CLI does not configure those settings.

For an OAuth Interactive deployment, the sequence is:

```mermaid
flowchart LR
    A[Broker browser sign-in] --> B[Fresh OAuth accessToken]
    C[HostLookup] --> D[uniqueKey and service routing]
    B --> E[Interactive session exchange]
    D --> E
    F[Interactive app credentials] --> E
    E --> G[Final Interactive session token]
```

Your approved SDK/session manager performs the exchanges. Supply the **final session token** to this CLI. Do not put a callback `accessToken`, `uniqueKey`, app key or app secret into `XTS_INTERACTIVE_TOKEN`.

Some deployments permit direct app-key login; others require OAuth first. An error such as `Invalid accessToken` means the direct app-key attempt has not produced a usable account session. Follow the deployment's documented flow rather than repeating the same request.

Marketdata has its own app credentials and login flow. A working Marketdata token permits its market-data calls; it does not authenticate account reads. Refer to the broker's Marketdata documentation or the [official Symphony SDK](https://github.com/symphonyfintech/xts-pythonclient-api-sdk) for the flow your deployment supports. This CLI does not select a production login host for you.

## 3. Enter only the service you have

From the installed repository:

```bash
python scripts/session.py --scope marketdata -- --json search RELIANCE
```

**Prompts:** complete Marketdata HTTPS service URL; then final Marketdata token, hidden while entered. **Success:** `source: broker` with matching instruments. Broad search can return several series/expiries; verify the instrument you select.

For account reads:

```bash
python scripts/session.py --scope interactive -- --json profile
```

**Prompts:** Interactive HTTPS service URL; then final Interactive token. Add `--dealer` only if your broker requires a client ID for that account type.

For the full workspace:

```bash
python scripts/session.py --scope both
```

**Check:** each entered token belongs to the service URL requested at that prompt. If only one service works, continue with that scope and resolve the other separately. The full `doctor` result expects both services even when a single-service command works.

## When a session is rejected

1. **Stop the failing account requests.** A successful installation or local `doctor` check does not establish broker access.
2. **Check API and account identity.** Use the matching product, service URL and final token. Do not swap tokens between API families or accounts.
3. **Renew through the approved broker sign-in flow.** If the browser rejects your password, use the broker's normal recovery/support route. Do not repeatedly submit a known-rejected password. If an OTP or other factor is requested, complete it on the broker page.
4. **Obtain the final session again.** If an authCode/accessToken is rejected, a fresh broker authorization may be required. An old value in a local file or Redis does not establish current validity.
5. **Re-enter the new final token through the helper.** It reuses existing environment variables, so replace any stale value in your own session manager before retrying.
6. **Verify one read first.** Use profile for account access or search for XTS Marketdata. Then proceed to further reads.

The CLI cannot unlock an account, reset a password, issue an OTP, override broker entitlements or prove a token's expiry from its mere presence. No failed broker request is replaced with demo data.

## After the helper exits

Tokens entered at the helper prompt exist only in that process. They do not appear in the parent terminal and are not saved for tomorrow. Run the helper again for another command, or provision environment variables through your own approved session manager. Activating `.venv` again does not restore a token.

Do not place passwords, session values, authorization codes or callback URLs in issues, screenshots, shell-history commands or public repositories. A personal session store or one machine's local launcher is not a dependency of these public projects.
