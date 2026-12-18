#!/usr/bin/env python3
"""Who trades Polymarket's crypto Up or Down markets: the group figures from the article, from the OrcaLayer API or from the
snapshot in data/.

The OrcaLayer API (Premium) returns the same aggregates the article uses:
  GET https://orcalayer.com/api/public/v1/crypto-updown/participants?days=30   who trades, by type, for each series and in total
It needs the header "Authorization: Bearer <key>". There are no wallet addresses in the response.

Usage
  export ORCALAYER_API_KEY=sk_orca_...          # Premium key, https://orcalayer.com/docs/api
  python3 updown_participants.py                # live figures for the last 30 days
  python3 updown_participants.py --days 7       # the last 7 days
  python3 updown_participants.py --snapshot     # the December 15, 2026 snapshot in ../data (no key needed)

Live numbers move every day, since the window is the last N UTC days, today included. To reproduce the article exactly, use
--snapshot. The persistence test (ranked on November 16 to 30, measured on December 1 to 15) is not in the API; its results are
in ../data/persistence_*.csv. Only the Python 3.9+ standard library is used.
"""
import argparse
import json
import os
import sys
import urllib.request

API = 'https://orcalayer.com/api/public/v1/crypto-updown/'
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
NAMES = {'market_maker': 'Market makers', 'directional_bot': 'Directional bots', 'smart_money': 'Smart Money (OrcaLayer label)',
         'other': 'Everyone else'}


def load(days, snapshot):
    if snapshot:
        if days != 30:
            sys.exit('the snapshot in data/ covers 30 days; run without --snapshot for other windows')
        return json.load(open(os.path.join(DATA, 'participants_days_30.json')))
    key = os.environ.get('ORCALAYER_API_KEY')
    if not key:
        sys.exit('set ORCALAYER_API_KEY to a Premium key, or run with --snapshot')
    req = urllib.request.Request(API + f'participants?days={days}',
                                 headers={'Authorization': 'Bearer ' + key, 'User-Agent': 'updown-participants/1.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


def money(x):
    a = abs(x)
    s = f'${a / 1e6:.2f} million' if a >= 1e6 else f'${a:,.0f}'
    return ('-' if x < 0 else '+') + s


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--days', type=int, default=30)
    ap.add_argument('--snapshot', action='store_true', help='use the December 15, 2026 snapshot in data/')
    a = ap.parse_args()
    part = load(a.days, a.snapshot)
    series = {s['series']: s for s in part['series']}
    tot = series['all']
    print(f"Window: last {part.get('days', a.days)} days" + (f" up to {part['as_of']}" if part.get('as_of') else '')
          + f"; 12 series, volume ${tot['volume_usd'] / 1e6:,.1f} million (buyer's and seller's side of each trade)\n")
    print(f"{'Group':32} {'Wallets':>8} {'Volume':>8} {'P&L after fees':>16} {'In profit':>10}")
    for t in tot['types']:
        print(f"{NAMES.get(t['type'], t['type']):32} {t['wallets']:>8,} {t['volume_share'] * 100:>7.1f}% {money(t['pnl_usd']):>16} "
              f"{t['wallets_in_profit_share'] * 100:>9.0f}%")
    print(f"{'All groups together':32} {'':>8} {'':>8} {money(sum(t['pnl_usd'] for t in tot['types'])):>16}   (= taker fees paid)\n")

    print(f"{'Series':10} {'Volume':>16} {'Market makers':>16} {'Everyone else':>16}")
    for name, s in series.items():
        if name == 'all':
            continue
        t = {x['type']: x for x in s['types']}
        print(f"{name:10} {'$' + format(round(s['volume_usd']), ','):>16} {money(t['market_maker']['pnl_usd']):>16} "
              f"{money(t['other']['pnl_usd']):>16}")
    rest = [s for n, s in series.items() if n != 'all']
    lost = sum(1 for s in rest if {x['type']: x for x in s['types']}['other']['pnl_usd'] < 0)
    mm = sum(1 for s in rest if {x['type']: x for x in s['types']}['market_maker']['pnl_usd'] > 0)
    print(f"\n'Everyone else' lost money in {lost} of {len(rest)} series; market makers made money in {mm}.")


if __name__ == '__main__':
    main()
