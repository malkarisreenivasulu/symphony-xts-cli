"""Enter an existing broker session privately, then run one CLI command.

Run from the repository after installing it. Tokens remain in this process only.
This helper does not log in, refresh tokens or load .env files.
"""
import argparse
import getpass
import os
import sys
from urllib.parse import urlsplit
from symphony_xts_cli.cli import main as cli_main


class SessionInputError(ValueError):
    pass


def ask(name, label, *, secret=False, url=False):
    value = os.environ.get(name, '').strip()
    if not value:
        if not sys.stdin.isatty():
            raise SessionInputError('Session entry needs an interactive terminal. Set the required environment variables for non-interactive use.')
        value = (getpass.getpass(label) if secret else input(label)).strip()
    if not value:
        raise SessionInputError(f'{name} cannot be empty. Use a current broker-issued session.')
    if url:
        try:
            parsed = urlsplit(value)
            valid = (parsed.scheme == 'https' and bool(parsed.hostname) and
                     not any([parsed.username, parsed.password, parsed.query, parsed.fragment]))
            parsed.port  # Validate a supplied port without making a request.
        except ValueError:
            valid = False
        if not valid:
            raise SessionInputError(f'{name} must be an HTTPS service URL without credentials, query or fragment.')
        value = value.rstrip('/')
    os.environ[name] = value


def configure(scope='both', dealer=False):
    services = ['interactive', 'marketdata'] if scope == 'both' else [scope]
    for service in services:
        prefix = 'XTS_' + service.upper()
        ask(prefix + '_URL', service.capitalize() + ' HTTPS service URL: ', url=True)
        ask(prefix + '_TOKEN', service.capitalize() + ' session token (hidden): ', secret=True)
    if dealer:
        ask('XTS_CLIENT_ID', 'Broker-required client ID: ')



def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
        epilog='Put -- before the CLI arguments. With no CLI arguments, opens the workspace. Required values are prompted only when missing.')
    parser.add_argument('--scope', choices=['interactive', 'marketdata', 'both'], default='both', help='Which existing sessions to enter; default: both')
    parser.add_argument('--dealer', action='store_true', help='Also prompt for the broker-required client ID')
    parser.add_argument('command', nargs=argparse.REMAINDER, help='CLI arguments after --, for example -- --json profile')
    args = parser.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    try:
        if '--demo' not in command:
            configure(args.scope, args.dealer)
        return cli_main(command)
    except SessionInputError as exc:
        print(f'Session setup: {exc}', file=sys.stderr)
        return 2
    except (EOFError, KeyboardInterrupt):
        print('Session entry cancelled; no broker request was made.', file=sys.stderr)
        return 130


if __name__ == '__main__':
    raise SystemExit(main())
