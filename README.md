# Polymarket Up or Down markets: who trades them and who wins

**December 2026.** Research by the [OrcaLayer](https://orcalayer.com/?utm_source=github&utm_medium=readme&utm_campaign=updown-participants) team using Polymarket trades.
Write-up: [Polymarket Up or Down Markets: Who Trades Them and Who Wins](https://orcalayer.com/blog/polymarket-up-or-down-who-wins?utm_source=github&utm_medium=readme&utm_campaign=updown-participants&utm_content=article).

We track 12 of Polymarket's crypto Up or Down series (Bitcoin, Ethereum, Solana and XRP, rounds from five minutes to a day). We
split the wallets that traded them in the 30 days to December 15, 2026, into four groups, compared what each group made after
fees, and checked whether the best wallets of one two-week period stayed ahead in the next. This repository has the aggregated
results and a script that fetches the same group figures from the OrcaLayer API. There are no wallet addresses in it, by design.

## Results

| Group | Wallets | Share of volume | P&L after fees | Wallets in profit |
|---|---|---|---|---|
| Market makers | 491 | 41.5% | +$1.16 million | 66% |
| Directional bots | 967 | 18.6% | +$193,000 | 46% |
| Smart Money (OrcaLayer label) | 3,499 | 4.6% | +$375,000 | 58% |
| Everyone else | 48,826 | 35.3% | -$5.49 million | 22% |

12 series, November 16 to December 15, 2026; $546 million of volume, counting the buyer's and the seller's side of each trade.
Trading between wallets is zero-sum, so the groups together lost exactly the taker fees they paid: $3.76 million.

Persistence: wallets with at least 50 rounds, ranked by their results from November 16 to 30 only and measured from December 1
to 15. The top 100 earners of the first half, by type:

| Top 100 earners of Nov 16 to 30 | Wallets | P&L, Nov 16 to 30 | P&L, Dec 1 to 15 |
|---|---|---|---|
| Market makers | 55 | +$565,000 | +$372,000 |
| Directional bots | 21 | +$244,000 | +$20,000 |
| Not classified as bots | 24 | +$223,000 | -$112,000 |

The market makers stayed ahead, but they trade both sides of most rounds, so there is no side to follow. The rest of the list did
not hold.

## Data

`data/participants_days_30.json`: for each of the 12 series and for all of them together (`all`), the four groups with `wallets`,
`wallet_rounds`, `volume_usd`, `volume_share`, `pnl_usd` (after fees), `pnl_per_volume` and `wallets_in_profit_share`. Window:
the last 30 UTC days up to December 15, 2026 (snapshot taken at 10:48 UTC, last day partial).

`data/persistence_nov16-30_to_dec1-15.csv`: all wallets with at least 50 rounds, and the top 10% of them by P&L per dollar traded
on November 16 to 30, with how many traded again on December 1 to 15, the share in profit among those, and their P&L.

`data/persistence_top100_by_type.csv`: the top 100 earners of November 16 to 30 split by their type as of December 15, with P&L
in both halves.

## Check it yourself

    export ORCALAYER_API_KEY=sk_orca_...          # Premium key: https://orcalayer.com/docs/api
    python3 scripts/updown_participants.py        # live figures for the last 30 days
    python3 scripts/updown_participants.py --days 7
    python3 scripts/updown_participants.py --snapshot     # the December 15 snapshot in data/, no key needed

The script calls `GET https://orcalayer.com/api/public/v1/crypto-updown/participants?days=N` and prints the results table and the
per-series figures. Live numbers move every day, since the window is the last N days; `--snapshot` reproduces the article
exactly. The persistence test is not in the API: its results are the two CSV files above. Python 3.9+ standard library only.

## Method

- Series: Bitcoin 5-minute, 15-minute, hourly and daily; Ethereum 15-minute, hourly and daily; Solana 15-minute and hourly; XRP
  5-minute, 15-minute and hourly. XRP 5-minute is in the data only from late November. Every fill, from OrcaLayer's index of
  Polymarket trades.
- Volume counts both sides of each trade; on the rounds we checked it is close to the volume Polymarket shows.
- P&L: each wallet's own fills, after fees, with every share paid out at $1 or $0 when its round settles. It matches Polymarket's
  records to the cent, except for shares a wallet got by splitting $1 into one Up and one Down share. Maker and taker rebates are
  not included.
- Types: a bot played at least 100 rounds over at least 24 hours and traded in most hours of the day. Market makers are bots that
  trade both Up and Down in at least 60% of their rounds (or 30% to 60% with small average trades); directional bots are the other
  bots. Types come from a nightly classification over the previous seven days, and each wallet keeps its latest type for the whole
  window. Smart Money is OrcaLayer's label from a wallet's whole Polymarket record, for wallets that are not bots here. Everyone
  else is the rest.
- Persistence: the ranking uses November 16 to 30 only; types are as of December 15.

## What is not here

Wallet addresses, lists of wallets and any ranking of Up or Down traders. This is research, not financial advice.

## More from OrcaLayer

- [Polymarket Bitcoin Up or Down: what 9,197 five-minute rounds show](https://orcalayer.com/blog/polymarket-bitcoin-up-or-down-5-minute-rounds?utm_source=github&utm_medium=readme&utm_campaign=updown-participants)
- [OrcaLayer API](https://orcalayer.com/docs/api?utm_source=github&utm_medium=readme&utm_campaign=updown-participants) and [MCP server](https://orcalayer.com/docs/mcp?utm_source=github&utm_medium=readme&utm_campaign=updown-participants)

## License

Text, data and code: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use freely, credit "OrcaLayer Research" with a link.
