# Data, attribution and privacy

## Source

- **Dataset:** SoccerMon — A large-scale multivariate soccer athlete health, performance, and position monitoring dataset
- **Record:** Zenodo 10033832, version v1. File used: `subjective.zip` (705.8 kB), MD5 `a3e86aeca611f77c9331a535eae00bf7`
- **Licence:** Creative Commons Attribution 4.0 International (as stated on the Zenodo record, the Simula dataset page and the paper)
- **Citation (paper):** Midoglu, C., Kjæreng Winther, A., Boeker, M. et al. A large-scale multivariate soccer athlete health, performance, and position monitoring dataset. *Scientific Data* 11, 553 (2024). https://doi.org/10.1038/s41597-024-03386-x
- **Citation (dataset):** SoccerMon, Zenodo, https://doi.org/10.5281/zenodo.10033832
- **Consent and approval (per the paper):** all players gave written informed consent, including to open publication; approved by the Norwegian data protection authority (reference 296155); identifiers replaced by random IDs.

## What this repository does with it

- Downloads `subjective.zip` from Zenodo, checks its MD5 and extracts **only** `wellness/*.csv`, `training-load/daily_load.csv` and `training-load/session.json`.
- Never extracts or reads `injury/`, `illness/`, `game-performance/` or the objective (GPS) archives.
- Stores nothing from the dataset in git. Raw and derived tables live under `data/`, which is git-ignored.

## Output rules (enforced by `wsa.privacy` and tests)

1. No player identifier appears in any table, figure, log or text output.
2. No per-player time series or per-player calendars are published. Player-level distributions are shown sorted and unlabelled.
3. Only aggregate results are published.
4. No analysis attempts to infer who a player or team is.

The data were published openly by its authors with consent. These rules exist anyway because the teams are small and wellness items (mood, stress, sleep) are close to health information.

*Not legal advice.* The original collection and publication of the data are governed by Norwegian law and the GDPR; the dataset authors report written informed consent and approval by the Norwegian data protection authority (see above). Because this project is carried out in Turkey, Turkey's Personal Data Protection Law (KVKK, Law No. 6698) is also relevant: Art. 28(1)(b) excludes data that have been anonymised for research, planning and statistics from the law's scope. The rules above are meant to keep this project's outputs at that standard.

## CC BY 4.0 attribution (per the license's Section 3(a))

When this repository's results, figures or write-ups are shared, the following is kept with them:

- **Creator:** Midoglu, C., Kjæreng Winther, A., Boeker, M. et al. (SoccerMon authors, Simula / SimulaMet)
- **Title and source:** SoccerMon, Zenodo record 10033832, https://doi.org/10.5281/zenodo.10033832
- **Licence:** CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ (legal code: https://creativecommons.org/licenses/by/4.0/legalcode.txt)
- **Modifications:** only the subjective archive is used; wide tables are reshaped to long format; only aggregate statistics derived from the wellness and training-load files are published. No data file is redistributed.
- **No endorsement:** the dataset authors have not reviewed or endorsed this project.

Every figure carries the line "Data: SoccerMon (Midoglu et al. 2024), CC BY 4.0".
