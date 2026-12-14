# Predicting the 2026 Las Vegas Grand Prix

[Versión en español](README.es.md)

The final project for *Laboratorio de Datos* (B.Sc. in Physics, Universidad de Buenos Aires, 2026), a group project with Lucas Virzi and Franco Villegas. Days before qualifying, we tried to answer four questions about the Formula 1 race in Las Vegas: what the starting grid would look like, who would gain the most places on the first lap, whether there would be a safety car, and how the race would finish.

The rule we held ourselves to was that every model had to beat a simple baseline, with a confidence interval that excludes zero. Otherwise we said the model didn't add anything. That happened more than once. The race has since been run, so this page also compares the prediction with what actually happened.

![Prediction vs. actual result](figures/prediction_vs_race_en.png)

## Data

Two public sources, 2021 to 2026: [Jolpica](https://api.jolpi.ca/ergast/) for grids, qualifying, lap-1 positions and results, and [OpenF1](https://openf1.org) for weather, tyres, practice pace and race-control messages (where the safety cars come from). OpenF1 only starts in 2023. Each OpenF1 session is matched to the closest Jolpica race by date, and drivers by their three-letter code: 455 of 495 sessions and 85 of 86 driver-seasons matched. The result is 134 races and 2,718 rows, one per driver and race.

The rule that matters most is that a prediction for a race can only use what was known before it. Every historical variable is computed with a one-race shift, and averages are taken per race first, so two teammates don't leak into each other. The Las Vegas rows are added to the table with an empty result and go through exactly the same calculations as any past race.

## Method

From those rows we built features in a few groups: recent form of the driver and the team over 5 and 15 races, history at the circuit, championship pressure, crashes and retirements, and weather. Some of them needed real work. In recent seasons Jolpica no longer says "accident" or "collision" when a car retires, it just says "Retired", so the crash count came out empty. We got it back by cross-matching with race-control messages that name the driver in an incident, which took 2026 from 0 detected crashes to 37. A rookie with only one race has his values blended with his team's, which counts as 8 races of the driver; we chose that 8 by checking which value best predicted the next result of drivers with fewer than 10 races.

Variables were kept only if they existed for at least half the rows and for Las Vegas, weren't redundant with a better one (correlation above 0.85), and, for squares and interactions, only if they lowered the cross-validated error. Several features we liked, such as the weather, didn't survive.

The split is temporal within each season: the first 70% of the races for training, the last 30% for testing. Each model is compared with a baseline, and the difference is bootstrapped over races 2,000 times.

| Question | Baseline | Best model | Result on the test races |
|---|---|---|---|
| Starting grid | average of the last 5 qualifyings | Ridge | 3.40 vs 3.59 places of error per driver; a small but real improvement |
| Places gained on lap 1 | typical gain from that grid slot | Ridge | Spearman correlation 0.34 vs 0.27, 95% CI of the difference [0.024, 0.115] |
| Safety car | always predict the historical 48% | none | no model beats it: AUC 0.50 and a permutation test p-value of 0.50 |
| Finishing order | finish in the order they start | Ridge | 3.61 vs 3.65 places with the predicted grid; not distinguishable |

## What we found along the way

**Gaining places is not the same as starting well.** The drivers who gain the most on lap 1 are the ones starting near the back, simply because there are more cars to pass. So we built a start-quality score that compares each start only with other starts from the same grid slot and expresses it as a percentile. Gaining one place from 3rd is exceptional, while gaining one from 19th is normal. With that score, the best starters are drivers you would expect, led by Verstappen and Leclerc. Before the correction, Sainz and Pérez were on top only because they usually start near the back.

![Start quality per driver](figures/start_quality_en.png)

**A hypothesis that didn't hold.** We expected teams with strong engines to qualify better on power circuits (Spa, Monza, Las Vegas). They do qualify about 2.7 places ahead, but on all tracks alike: the difference between power circuits and the rest was −0.010, with a 95% interval of [−0.080, 0.062].

**Safety cars have no signal in this data.** We tried logistic regression, random forest, XGBoost, SVM and KNN. None beat the historical rate, and shuffling the labels showed that their AUC was what chance alone gives. For Las Vegas we used the 48% base rate.

**Soft tyres at the start.** At equal grid slots, starting on softs was associated with 0.36 fewer places on lap 1, but the interval includes zero, so there is no evidence either way.

## The prediction

For the finish, the model's error on each driver in the test races was used to simulate the race 5,000 times, which gives a probability and an 80% range for each driver. On the test races, 83% of the real finishes fell inside that range.

Before qualifying, the model put Antonelli on pole and as the most likely winner (41%), with Hamilton and Leclerc completing the podium. Verstappen, predicted 4th, was the safest bet, with a 97% chance of scoring points.

## What actually happened

Verstappen won from pole, ahead of Norris and Piastri, in a chaotic race with a safety car, a Ferrari collision and four cars that didn't finish or didn't start ([official result](https://www.formula1.com/en/results/2026/races/1300/aa/race-result)). Comparing it with the prediction ([`tools/compare_with_race.py`](tools/compare_with_race.py)):

- The predicted grid was off by 3.8 places per driver on average, a bit worse than the 3.4 from testing. Verstappen took pole, and we had him 4th.
- The predicted finishing order was off by 4.2 places per driver, with a rank correlation of 0.70. Taking the real grid as the finishing order would have been off by 5.0 places, so in this race the model, without knowing qualifying, beat the "finish as they start" rule applied to the real grid.
- 15 of the 22 drivers finished inside their 80% range (68%). The misses include the drivers who climbed from far back, like Piastri from 17th to 3rd and Sainz from 20th to 8th, and Lindblad, who spun out behind the safety car.
- There was a safety car. We had given it 48%, which is all the data allowed.

One race can't confirm or refute a model. Still, the result matches what testing told us: the model is useful for saying who is a candidate for the podium and the points, not for getting the exact order right.

## Repository

The [notebook](notebooks/f1_las_vegas_2026.ipynb) is the final version we presented, with the outputs of its run on Google Colab. It expects the data downloaded from Jolpica and OpenF1 as parquet files in `data_ergast/` and `data_openf1/` (on Colab, in a Drive folder), and section 1.5 downloads any race that is missing. The notebook and its comments are in Spanish. The tables that the prediction produced are in [`results/`](results), next to the actual race result, and the [presentation](presentation/presentacion_grupo9.pdf) is the one we gave in class.

```bash
pip install -r requirements.txt
python tools/compare_with_race.py      # prediction vs. race, and the figures on this page
```
