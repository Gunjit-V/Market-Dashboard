# Nifty 50 one-minute candle coverage

Audit checkpoint, 6 December 2026. Scope covers the NSE spot index only. All times below are IST and refer to the start of a candle.

## Evidence and findings

The saved feature dataset contains 697 distinct decision dates from 21 November 2023 through 11 September 2026. Its decision grid has a row even when a source candle is absent. I used the underlying candle-quality findings in the companion manifest to identify missing minutes, and the Parquet dates to check which sessions the feature build represented.

The [interval ledger](nifty-1m-snapshot-gaps.csv) reconciles all 454 distinct timestamps explicitly flagged missing in the manifest. Its 35 intervals have inclusive endpoints. These are historical observations and require a fresh database comparison before repair.

| Period | Finding | Treatment |
|---|---|---|
| 19 July 2024 | The source validator counted 366 bars. All nine flagged minutes form one gap, 11:11 through 11:19. | Check those nine keys in the current database. Request any still missing from the historical feed and verify the returned timestamps. |
| 21 October 2025 | All 138 flagged minutes fall outside the exchange's 13:45–14:45 Muhurat session. | Exclude these flags from repair. Check coverage inside the special session against raw rows. |
| 3 August–11 September 2026 | All 307 flagged minutes across 30 sessions fall between 15:15 and 15:28. The closing auction began on 3 August. | Compare auction prints separately with the vendor feed. Sparse prints in this window alone do not establish a collector outage. |
| 1 November 2024 | The evening Muhurat session has no decision date in the feature export. | Inspect raw bars from 18:00 through 18:59 before attributing this to data loss. |
| After 11 September 2026 through 4 December 2026 | Outside the saved feature snapshot. | Await current raw candles to identify whole missing sessions, gaps at session boundaries, and interior gaps. |

The old validator reports gaps between observed timestamps and the feature builder selects observed session dates. Missing opens, closes or entire sessions can therefore escape the ledger. Four Saturday warnings also concern observed bars on 20 January, 2 March and 18 May 2024 and 1 February 2025. A weekend label alone is insufficient reason to remove those bars. Dataset-wide coverage and research-ready dates remain open.

Sources for the session exceptions include the [2024 NSE Muhurat circular](https://nsearchives.nseindia.com/content/circulars/CMTR64628.pdf), [2025 NSE Muhurat circular](https://nsearchives.nseindia.com/content/circulars/CMTR70319.pdf), and [SEBI annual report on the August 2026 auction change](https://www.sebi.gov.in/reports-and-statistics/publications/aug-2026/SEBI%20ANNUAL%20REPORT%202025_26.pdf#page=71).

## Continuing from the current database

The workspace was denied access to PostgreSQL on both localhost addresses and could not resolve the Angel One API hostname. Zero candles were fetched or written. A current export can be produced on the Windows machine with PostgreSQL running, from the project root:

```powershell
.\venv\Scripts\python.exe -m scripts.export_nifty_minutes
```

The command reads the NSE Nifty 50 spot instrument in a consistent, read-only transaction and writes `data/nifty_50_1m.csv.gz`. It includes the original timestamps, OHLC and volume. The collectors can stay stopped for the export. Compare this file to the session schedule first, backfill only unresolved continuous-session gaps from vendor observations, then rerun the same comparison and record the inserted keys.
