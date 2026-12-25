# Connect Symphony XTS CLI

[Start here](START_HERE.md) · [Session types and renewal](SESSIONS.md) · [Troubleshooting](TROUBLESHOOTING.md)

## 1. Bring the right session

Interactive and Marketdata are separate XTS services. Use the complete URLs and matching tokens issued by your broker. One successful service does not validate the other. The Symphony developer host is documentation/sample infrastructure, not an assumed production destination.

If you have only app credentials, begin with [sessions](SESSIONS.md). This release consumes current sessions; the public CLI and helper do not log in, refresh, revoke or persist them.

## 2. Choose the simple session-entry helper

From the repository folder, activate `.venv`, then run:

```bash
python scripts/session.py --scope interactive -- --json profile
```

The helper prompts for missing values and hides the token while you type. Supply values exactly as issued by the broker; do not add Python quotes around them. Existing environment values are reused.

**Success:** JSON contains `source: broker`. **Failure:** the error goes to stderr, and the process returns a nonzero exit code. Stop at a rejected session and follow [recovery](SESSIONS.md#when-a-session-is-rejected).

To inspect the helper itself:

```bash
python scripts/session.py --help
```

### Run a different command in the same pattern

```bash
python scripts/session.py --scope interactive -- --json holdings
python scripts/session.py --scope interactive -- --format csv positions
```

The first `--` separates helper options from CLI arguments. CLI global flags (`--json`, `--format`, `--demo`) go before the CLI subcommand. Token prompts apply to this one process; the next shell command does not inherit them. Use the helper with each command, or open its workspace and stay in that process.

### Open the workspace

```bash
python scripts/session.py
```

By default this asks for both services. Choose --scope interactive or --scope marketdata to enter only one service. An action for a missing service produces a configuration error; it never switches to demo.

### Windows without activation

Use `.venv\Scripts\python.exe scripts/session.py` with the same arguments. Tokens are hidden by the helper on Windows as well.

## 3. Environment variable reference

The application reads environment variables only. **Neither the CLI nor scripts/session.py automatically loads `.env` or `.env.example`.** The example file documents names; copying or editing it does not activate a session.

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

Use your own session manager to provision secrets for unattended read-only commands. Do not paste tokens directly into commands saved in shell history.

XTS_CLIENT_ID is optional for normal investor accounts. Set it only when your broker/account type requires it. The helper can ask for it with --dealer, for example python scripts/session.py --scope interactive --dealer -- --json profile. Do not use it to switch to another account implicitly.

## 4. Verify configuration versus access

```bash
symphony-xts-cli doctor
```

This checks the **parent terminal's** variable presence without contacting the broker. If you entered tokens only through the helper, a later direct `doctor` can still report them missing; that is expected.

```bash
python scripts/session.py --scope both -- doctor
```

This checks presence within the helper process. Even a successful doctor result says `network_checked: false` and `session_validity: not_checked`. A read such as profile or search is the access check.

The full doctor check expects both URLs and both tokens. With only Marketdata configured it may report configuration_ready: false while search/quote still work. With only Interactive configured, account reads may work while market-data commands fail.

## 5. Marketdata service setup

Run:

```bash
python scripts/session.py --scope marketdata -- --json search RELIANCE
```

Copy the exact broker segment and instrument ID from the search result, then use them for a quote:

```bash
python scripts/session.py --scope marketdata -- --json quote --exchange 1 --instrument 2885
```

The numbers are a request-shape example, not a promise about today's contract. Verify them against your own current search response. XTS uses numeric segments such as 1=NSECM and 2=NSEFO. Search is broad and can return many contracts; check series, expiry and lot size.

## 6. Connection behavior

HTTPS certificate verification stays enabled. Redirects are rejected, and no automatic HTTP retries are made. The request timeout is 15 seconds. Environment proxy settings are ignored; a managed proxy network may need broker/network support rather than a session change.

No network request runs on standalone workspace startup, doctor, capabilities, demo or order-preview. Explicitly selecting a broker action makes a request. Private machine launchers can behave differently; they are not a dependency of these standalone projects.
