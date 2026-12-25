# API contracts and architecture

```text
Shell / Textual workspace
           │
           ▼
       Service.run
   demo ───┤─── explicit broker adapter
           │           │
   synthetic fixtures  HTTPS transport
           │           │
           └── envelope + redaction
                       │
                 table / JSON / CSV
```

## Package layout

- `cli.py`: argument parsing, stdout/stderr contracts and output rendering.
- `core.py`: operation allowlist, timeout/error behavior, redaction, demo fixtures and local preview arithmetic.
- `adapter.py`: only this API family's endpoint and header mapping.
- `tui.py`: Textual screens and threaded fetches. No request is made on mount.
- `scripts/session.py`: optional hidden entry of existing tokens into one process; no session creation or persistence.
- `tests/`: mocked transport contracts, negative paths, demo isolation and headless terminal interaction.

Both repositories are independently installable. Their small presentation/transport scaffolds initially share a design, copied into each project; neither imports the other or KuberaOS. Fixes to common behavior must be ported and tested in both until a shared library is justified. This duplication is documented rather than hidden behind a missing local dependency.

## Endpoint mapping

| Operation | Method | Path relative to the configured service |
| --- | --- | --- |
| profile | GET | Interactive /user/profile |
| funds | GET | Interactive /user/balance |
| holdings | GET | Interactive /portfolio/holdings |
| positions | GET | Interactive /portfolio/positions?dayOrNet=NetWise |
| orders | GET | Interactive /orders |
| trades | GET | Interactive /orders/trades |
| search | GET | Marketdata /search/instruments?searchString=… |
| quote / depth | POST | Marketdata /instruments/quotes; message code 1501 / 1502 |
| candles | GET | Marketdata /instruments/ohlc |


XTS sends the service-specific token directly in Authorization. Optional clientID is attached only when configured. Quote snapshots use publishFormat=JSON. Numeric exchange and instrument IDs are validated locally; existence is still the broker’s responsibility.

No arbitrary method/path passthrough exists. The only POST requests are read-only quote queries. There are no broker login, order-placement, modification, cancellation or square-off endpoints in the transport.

## Data contract

```json
{
  "schema_version": 1,
  "project": "Symphony XTS CLI",
  "operation": "holdings",
  "source": "demo",
  "received_at": "<UTC retrieval time>",
  "freshness": "synthetic",
  "request": {},
  "data": [{"symbol": "DEMO-EQUITY", "quantity": 10}],
  "warnings": ["Synthetic data; not current market prices."]
}
```

Broker payload shapes are preserved under `data`, including their result envelope. Quotes may include encoded JSON strings, and historical responses may include delimiter-separated text. This release does not normalize them or compute indicators. API error envelopes are rejected rather than displayed as successful data.

`doctor` reports environment presence and `session_validity: not_checked`. `capabilities` lists implemented and unavailable features. `order-preview` reports `mode: preview_only`, `submitted: false`, decimal price/gross value, quantity, lot size and explicit limitations. It never enters the transport.

## Failure semantics

HTTP 401/403 are session failures, 429 is a rate-limit failure, redirects and other non-2xx responses fail. Timeouts are bounded and never automatically retried. Non-JSON, scalar JSON and known API failure statuses are rejected. Error bodies are omitted to avoid echoed credentials. No failed broker call falls back to demo data. Responses are in memory only; no session, order or account cache is created.

## Reference sources

- [Symphony Interactive docs](https://developers.symphonyfintech.in/doc/interactive/)
- [Symphony Marketdata docs](https://developers.symphonyfintech.in/doc/marketdata/)
- [Symphony official Python SDK endpoint inventory](https://github.com/symphonyfintech/xts-pythonclient-api-sdk/blob/main/Connect.py)
- [Jainam ProTrade v2 documentation](https://protrade.jainam.in/open-apidocs/v2/)
- [Jainam portfolio contracts](https://protrade.jainam.in/open-apidocs/v2/portfolio.html)
- [Existing Jainam Python SDK](https://github.com/malkarisreenivasulu/jainam-api-python)

Reviewed 25 December 2026. Some broker documentation paths currently serve a generic site or are inaccessible; endpoint mappings were cross-checked against existing local integrations and SDKs. Mocked contract tests establish request construction, not broker availability or entitlement.
