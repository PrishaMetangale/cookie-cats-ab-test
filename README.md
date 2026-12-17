# Cookie Cats A/B test: moving the first gate from level 30 to 40

Cookie Cats is a mobile puzzle game. At certain levels players hit a "gate" and either wait or pay to
continue. The game's maker tested moving the first gate from level 30 to level 40 on 90,189 new players
and recorded whether each one came back 1 day and 7 days after installing.

Data: real test results published by Tactile Entertainment (the game's developer) for DataCamp's
*Mobile Games A/B Testing* project. `src/get_data.py` downloads a copy and checks the row count.

## Result

| | gate at 30 | gate at 40 |
|---|---|---|
| players | 44,700 | 45,489 |
| back after 1 day | 44.8% | 44.2% |
| back after 7 days | **19.0%** | 18.2% |

Day 1: no clear difference (p = 0.07). Day 7: lower with the gate at 40 (p = 0.002, bootstrap 95%
interval for the gap 0.3 to 1.3 points). That's about 800 fewer players still around after a week per
100,000 installs. **Keep the gate at 30.**

![gap](reports/retention_gap.png)

## Things I checked before trusting it

- **The split isn't 50/50.** 49.6% vs 50.4% sounds close, but with 90k players it's unlikely to be chance
  (p = 0.009). I'd ask how players were assigned before running the next test.
- **One player played 49,854 rounds** in two weeks (next highest: 2,961). Rounds are compared by median
  and that player is left out of them.
- **Most players never see the gate.** 63% played fewer than 30 rounds, so they couldn't have reached
  level 30, and 4.4% never played at all. The effect on players who reach the gate is probably bigger
  than the overall numbers.
- **Comparing only players with 30+ rounds** looked like a cleaner test, but how far players get can
  depend on the gate itself, so the two groups would be filtered differently. I kept everyone who was
  assigned.

Full write-up: [reports/results.md](reports/results.md)

```bash
pip install -r requirements.txt
python src/get_data.py
python src/analysis.py
pytest -q
```
