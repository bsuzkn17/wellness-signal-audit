# What does "I'm tired" measure? Auditing daily wellness self-reports in elite women's football

In many professional football clubs, players fill in a short questionnaire on their phones every morning. They rate their fatigue, sleep quality and duration, muscle soreness, stress, mood and how ready they feel to train. Coaching and medical staff use these scores to adjust training load and to monitor injury risk. In recent years the same scores have also become inputs to machine-learning models that try to predict a player's condition.

## Data

The project uses **SoccerMon**, an open dataset prepared by researchers at Simula Research Laboratory in Norway and published in *Scientific Data* in 2024 (Midoglu et al., 2024). It covers two elite teams in the Norwegian women's top division over the 2020 and 2021 seasons, with about 17,000 daily questionnaires and training-load records entered by 50 players through the PmSys app. The players consented to open publication of their data, which are released under a CC BY 4.0 licence and may be reused with attribution.

## What has been done with these data

Several studies have used the dataset since its release. Long, Li and Zhang (2026, *PLOS ONE*), for example, tried to predict whether a player's readiness would drop the next day. Liu and Li (2026, *PLOS ONE*) examined how within-player deviations in training load, and their interaction with wellness, relate to lower-limb pain. Others have tested different machine-learning methods for injury prediction. Most of these studies use the questionnaire scores as **inputs** to a model; the measurement quality of the scores (how much they vary, why reports go missing) is rarely examined in its own right. The full literature review is in [`literature_review.md`](literature_review.md).

## What this project does

This project takes a step back and examines the scores themselves: **what do they actually measure?**

- Do players answer according to how they feel that day, or out of habit, giving similar scores every day?
- Are days without a questionnaire random, or do they cluster in particular situations?
- Does an association seen across the team also hold for an individual player?
- How much does the apparent success of a forecasting model depend on how it is tested, and does it really beat the simplest forecast, "repeat yesterday's score"?

## Who can use the results

- **Performance analysts and coaches at clubs** can see which questionnaire items carry real information and which barely change for many players. They can see why a player should be compared with her own baseline rather than the team average, and when missing questionnaires become more frequent. When evaluating an AI product, they will also know the question to ask: "Is this model better than a simple average?"
- **Sport-science researchers** get an example that quantifies long-standing concerns about the reliability of wellness questionnaires, on an open dataset and in a form anyone can reproduce.
- **Data scientists** get a concrete case of how a model can look better than it is depending on the way it is tested.
- **The team that built the dataset** gets feedback that may help in a future release, for instance that scale directions are documented only in screenshots and secondary sources, that the range of the stress scale is reported inconsistently, and that rest days are not recorded separately from days with nothing logged.

## References

- Midoglu, C. et al. (2024). A large-scale multivariate soccer athlete health, performance, and position monitoring dataset. *Scientific Data*, 11, 553. https://doi.org/10.1038/s41597-024-03386-x
- SoccerMon dataset, Zenodo (CC BY 4.0). https://doi.org/10.5281/zenodo.10033832
- Long, H., Li, L. and Zhang, L. (2026). *PLOS ONE*, 21(9), e0358036. https://doi.org/10.1371/journal.pone.0358036
- Liu, Y. and Li, H. (2026). *PLOS ONE*, 21(11), e0362663. https://doi.org/10.1371/journal.pone.0362663
