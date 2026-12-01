# Weekly Assessment Analysis: DSA and Frontend, Weeks 1–4

## 1. Scope and assumptions

- **Inputs:** 2 design files (DSA, Frontend) and 8 result exports (4 weeks × 2 tracks). Only Weeks 1–4 have results.
- **Attempted** means `attempt_status = ATTEMPTED`. Every export lists about 9,730 invited rows, so the percentages below use attempted candidates as the base.
- **Cut-offs** are taken from the design files, because the `cut_off_mark` column is blank in every export:
  - DSA MCQ: 15 / 20 (75%)
  - DSA Coding: 22 / 40 (55% of 40)
  - Frontend MCQ: 15 / 20 (75%)
- `candidate_result` and `verdict` are blank in every export, so pass/fail here is derived from the cut-offs above.
- `user_trust_score` is blank in every export and is not used.

## 2. Headline numbers

| Track | Week | Attempted | MCQ ≥ cut-off | Coding ≥ cut-off | Both sections ≥ cut-off |
|---|---|---|---|---|---|
| DSA | W1 (Nov 10) | 181 | 153 (85%) | 135 (75%) | 122 (67%) |
| DSA | W2 (Nov 15) | 27 | 18 (67%) | 15 (56%) | 14 (52%) |
| DSA | W3 (Nov 15) | 14 | 9 (64%) | 12 (86%) | 9 (64%) |
| DSA | W4 (Nov 15) | 13 | 7 (54%) | 9 (69%) | 7 (54%) |
| Frontend | W1 (Nov 10) | 130 | 121 (93%) | n/a | n/a |
| Frontend | W2 (Nov 10) | 113 | 98 (87%) | n/a | n/a |
| Frontend | W3 (Nov 15) | 24 | 20 (83%) | n/a | n/a |
| Frontend | W4 (Nov 15) | 21 | 16 (76%) | n/a | n/a |

Frontend W1–W4 are MCQ-only in the results, so there is no coding section to score.

## 3. Attendance (candidates attempting)

- **DSA:** 181 → 27 → 14 → 13. Only 20 of the 181 Week 1 attempters came back in Week 2, and 10 candidates attempted all four weeks.
- **Frontend:** 130 → 113 → 24 → 21. 111 of 130 Week 1 attempters returned in Week 2, then the count drops sharply. 14 candidates attempted all four weeks.

Week 1 invitations went out on Nov 9. Weeks 2–4 invitations went out on Nov 13. Some of the drop may reflect that change, not candidate interest alone. This needs checking before drawing conclusions.

## 4. Findings

### DSA Week 1 (the largest cohort, 181 attempts)

1. **MCQs are on target, coding is the bottleneck.** 85% clear the MCQ cut-off, but coding is where candidates fall short.
2. **Coding completion is split.** 88 candidates finished all questions and every one of them scored 40/40. Another 60 ended with the Quit button, averaging 21 points (median 26). Overall, only 90 of 178 coders (51%) reached full marks.
3. **19 candidates scored 0 on coding.** Of those, 11 quit with the Quit button, 5 hit the inactivity warning limit, 2 were flagged for face-not-detected, and 1 ran out the duration. Several left in under a minute.
4. **Speed outliers.** 14 candidates got full marks on coding in under 10 minutes, the fastest at about 6.4 minutes. It is worth checking whether these are genuine or whether questions leaked.
5. **Proctoring signals are high.** 47 of 181 (26%) have at least one integrity flag. 10 have two or more, and 2 have three or more.
   - Audio violations: 83 candidates had at least one. One candidate had 54.
   - Left the window: 51 candidates.
   - Face not detected: 46 candidates.
   - Multiple faces: 12 candidates.
   - Fullscreen violated: 17 candidates.
6. **Coding time.** The average coding attempt was about 24 minutes against a 70-minute paper, so most candidates were not running out of time. The data does not show why they stopped; that needs a look at the question difficulty.

### DSA Weeks 2–4 (small samples)

- Pass rates for both sections are 52%, 64% and 54%. These samples are too small (13–27) to read as trends.
- Week 2 had a high Quit-button rate (16 of 26 coders quit early). This may point to a question-difficulty or UX issue, or to the proctoring pressure. It should be checked against the Week 2 questions.
- About 70% of Week 2 coders (18 of 26) scored below 40. Coding averaged 27 points.

### Frontend Weeks 1–4

- MCQ pass rate falls each week: 93% → 87% → 83% → 76%. The trend is clear in the weekly data, but Weeks 3–4 have only 21–24 candidates.
- Integrity flags are low. Week 1 had 7 of 130 candidates with a single flag and none with two or more. Other weeks are similar.
- Average MCQ score: Week 1 17.6/20, Week 2 17.0/20, Week 3 16.5/20, Week 4 15.4/20.

## 5. Suggested actions

1. **Confirm the Week 2–4 invitation list.** Find out whether the drop in attempts reflects a smaller invite pool, a different invite batch, or a real drop-off.
2. **Review DSA Week 1 coding questions** for difficulty. About half of coders (88 of 178) did not reach full marks, and 60 quit the coding round early. Check whether the questions match the L1 level and the intended "2 Easy, 1 Medium" split.
3. **Investigate the 14 fast full-score candidates** (under 10 minutes) and the candidates with audio-violation counts above 10, for integrity review.
4. **Check the Week 2 quit pattern** (16 quits out of 26 coders) against that week's question set and proctoring setup.
5. **Fill in the blank result fields.** The `cut_off_mark`, `candidate_result` and `verdict` columns are empty in every export. Populating them would remove the need to derive pass/fail manually.
6. **Fix design typos** in the DSA design file: "MCQa" (should be "MCQs"), "Arrray Hashing", and "Linket List".

## 6. Data quality notes

- `user_trust_score` is blank in all 8 exports.
- Weeks 2–4 exports show `invited_on` dates of Nov 13, while Week 1 shows Nov 9. The invited pool appears to be the same ~9,730 rows in every export.
- A few DSA candidates (1–2 per week) have a blank `Coding end reason`.
- The Frontend exports have no coding columns for Weeks 1–4, so the Frontend design's "Web Coding" items do not appear in these results.
