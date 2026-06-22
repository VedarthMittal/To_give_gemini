# Raw NFC Source Review

Generated: 2026-06-01

## Purpose

The frozen scalar audit flagged unusually large NFC monthly changes for Malta in
September 2023 and Ireland in September 2024. This review checks those panel
rows against the downloaded raw ECB MIR source file:
`data/raw/mir_nfc_lending_rates.csv`.

Raw source SHA256:
`F21529FDBECB1B0F180DBDFDEAC6B6F3BFF4A82B6F9AE44089773B753011EF86`

Processed panel SHA256:
`3B59CC1B0FE1E2ABF9F637F5D908AA3A6895D98D18BB28C571359A1B0D8157B0`

## Findings

| Country | Raw ECB MIR key | Prior month | Review month | Next month | Panel monthly change | Finding |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Malta, September 2023 | `MIR.M.MT.B.A2I.AM.R.A.2240.EUR.N` | 6.05 | 4.09 | 5.18 | -1.96 pp | Raw ECB MIR file contains the same published level. |
| Ireland, September 2024 | `MIR.M.IE.B.A2I.AM.R.A.2240.EUR.N` | 5.72 | 4.41 | 5.13 | -1.31 pp | Raw ECB MIR file contains the same published level. |

Both raw rows have `OBS_STATUS=A` and `OBS_CONF=F` in the downloaded source.
The preprocessing code directly selects `REF_AREA`, `TIME_PERIOD`, and
`OBS_VALUE`, merges by country and month, and calculates first differences
within country. No duplicate `REF_AREA,TIME_PERIOD` rows exist in the raw NFC
file.

## Decision

The two observations are genuine values in the downloaded ECB MIR source file,
not parsing errors. They remain economically unusual and can be acknowledged as
outlying published observations, but the raw-source evidence does not support a
correction to `data/processed/panel.csv`. The panel was not changed.

