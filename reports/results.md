# Cookie Cats: does moving the first gate hurt retention?

## Was the split fair?

gate_30: 44,700 players, gate_40: 45,489 (49.6% / 50.4%).
If the split were really 50/50, a gap this big would happen by chance with p = 0.0087. So the assignment wasn't perfectly even. Early play looks alike in both groups (players who never played a round: 4.3% vs 4.5%), so I still read the result, but I'd ask the team how users were assigned.

## One extreme player

One gate_30 player logged 49,854 rounds in the first two weeks; the next highest is 2,961. That one row moves the average rounds for the whole group, so rounds are compared by median and that player is left out of the rounds numbers. Retention is a yes/no per player, so it stays in.

## Result

| version   |   players |   day1 |   day7 |   median_rounds |
|:----------|----------:|-------:|-------:|----------------:|
| gate_30   |     44700 |   44.8 |   19   |              17 |
| gate_40   |     45489 |   44.2 |   18.2 |              16 |

- Day-1 retention: 44.8% vs 44.2%, p = 0.074. Not a clear difference.
- Day-7 retention: 19.0% vs 18.2%, p = 0.0016. Bootstrap 95% interval for the gap: 0.34 to 1.32 points, all above zero.
- Per 100,000 new players that is about 800 more still playing after a week with the gate at level 30.

## Who the change could even affect

- 4.4% of players installed and never played a single round (same in both groups). That's an onboarding problem the gate can't fix.
- 63% played fewer than 30 rounds in their first two weeks, so they never reached level 30 and saw no gate in either version. For players who do reach it, the effect is probably bigger than the overall numbers show.

## A comparison I didn't trust

My first idea was to compare only players with 30+ rounds:

| version   |   retention_1 |   retention_7 |
|:----------|--------------:|--------------:|
| gate_30   |          80.1 |          43.9 |
| gate_40   |          80.2 |          43   |

But how far a player gets can itself depend on where the gate is, so this compares two groups that were filtered differently. The main result uses everyone who was assigned.

## Recommendation

Keep the gate at level 30. Moving it to 40 gives the same day-1 retention and lower day-7 retention. Before the next test, check the assignment so the split comes out even.
