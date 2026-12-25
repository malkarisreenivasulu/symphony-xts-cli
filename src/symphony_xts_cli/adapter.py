"""Symphony XTS adapter: explicit, read-only endpoint inventory."""
import os
from .core import CLIError

class Adapter:
    name = 'Symphony XTS CLI'
    description = 'Read-only Symphony XTS terminal workspace and scriptable CLI.'
    snapshots = True

    def required_env(self):
        return ['XTS_INTERACTIVE_URL', 'XTS_MARKETDATA_URL', 'XTS_INTERACTIVE_TOKEN', 'XTS_MARKETDATA_TOKEN']

    def secrets(self):
        return [os.getenv(k, '') for k in ('XTS_INTERACTIVE_TOKEN', 'XTS_MARKETDATA_TOKEN')]

    def request(self, operation, args):
        market = operation in {'search', 'quote', 'depth', 'candles'}
        prefix = 'XTS_MARKETDATA' if market else 'XTS_INTERACTIVE'
        base, token = os.getenv(prefix + '_URL', '').rstrip('/'), os.getenv(prefix + '_TOKEN', '').strip()
        if not base or not token:
            raise CLIError(f'Set {prefix}_URL and {prefix}_TOKEN, or use --demo.', 3)
        headers = {'Authorization': token, 'Accept': 'application/json'}
        params, payload, method = {}, None, 'GET'
        if market:
            paths = {'search': '/search/instruments', 'quote': '/instruments/quotes',
                     'depth': '/instruments/quotes', 'candles': '/instruments/ohlc'}
            if operation == 'search':
                params = {'searchString': args['query']}
            else:
                try:
                    exchange, instrument = int(args['exchange']), int(args['instrument'])
                except (ValueError, KeyError):
                    raise CLIError('XTS requires numeric exchange and instrument IDs.', 2) from None
                if exchange not in {1, 2, 3, 4, 11, 12, 13, 21, 51} or instrument <= 0:
                    raise CLIError('Invalid XTS segment or instrument identifier.', 2)
                if operation in {'quote', 'depth'}:
                    method = 'POST'
                    payload = {'instruments': [{'exchangeSegment': exchange, 'exchangeInstrumentID': instrument}],
                               'xtsMessageCode': 1502 if operation == 'depth' else 1501, 'publishFormat': 'JSON'}
                else:
                    try:
                        interval = int(args['interval'])
                    except ValueError:
                        raise CLIError('XTS compression must be an integer.', 2) from None
                    if interval <= 0:
                        raise CLIError('XTS compression must be positive.', 2)
                    params = {'exchangeSegment': exchange, 'exchangeInstrumentID': instrument,
                              'startTime': args['start'], 'endTime': args['end'], 'compressionValue': interval}
        else:
            paths = {'profile': '/user/profile', 'funds': '/user/balance',
                     'holdings': '/portfolio/holdings', 'positions': '/portfolio/positions',
                     'orders': '/orders', 'trades': '/orders/trades'}
            if operation == 'positions':
                params['dayOrNet'] = 'NetWise'
            client = os.getenv('XTS_CLIENT_ID', '')
            if client:
                params['clientID'] = client
        return method, base + paths[operation], headers, params, payload
