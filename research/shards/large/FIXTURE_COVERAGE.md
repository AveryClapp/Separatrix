# D119–120 · how much failure coverage did ranking change?

Exploratory replay of D117–118 and D120. Count target files and test IDs
with a failed call or setup error. The first three files are each
assigned to one worker before live claims. Counts describe potential
exposure before accounting for within-file order or run time.
Ranking uses no failure labels. The last two columns count affected
files and affected IDs in the first three files.

| Suite | Signal | Matches | Affected among matches | First files | First IDs |
|:--|:--|--:|--:|--:|--:|
| series | local | 0 | 0 | 1/2 | 1/3 |
| series | literal | 1 | 1 | 1/2 | 1/3 |
| series | fixture | 3 | 2 | 2/2 | 3/3 |
| series | hint | 2 | 1 | 2/2 | 3/3 |
| datetime | local | 0 | 0 | 3/14 | 40/177 |
| datetime | literal | 12 | 11 | 3/14 | 40/177 |
| datetime | fixture | 16 | 14 | 3/14 | 40/177 |
| datetime | hint | 15 | 14 | 3/14 | 40/177 |
| index | local | 0 | 0 | 1/4 | 8/20 |
| index | literal | 0 | 0 | 1/4 | 8/20 |
| index | fixture | 4 | 4 | 3/4 | 18/20 |
| index | hint | 4 | 4 | 3/4 | 18/20 |
