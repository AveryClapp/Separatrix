#set page(paper: "us-letter", margin: (x: 0.93in, top: 0.88in, bottom: 0.88in),
  footer: context [#set text(size: 9pt, fill: luma(85))
    Separatrix   /   Empirical software engineering #h(1fr) #counter(page).display("1 / 1", both: true)])
#set text(font: "Libertinus Serif", size: 11pt, lang: "en")
#set par(justify: true, leading: 0.55em)
#set heading(numbering: "1.")
#show heading.where(level: 1): set text(size: 15pt)
#show link: set text(fill: rgb("#1f3a68"))
#let tab(cols, ..cells) = {
  set text(size: 10pt)
  table(columns: cols, align: (x,y) => if x == 0 {left} else {right},
    stroke: none, inset: (x: 5pt, y: 4pt), table.hline(stroke: 0.65pt),
    ..cells.pos(), table.hline(stroke: 0.65pt))
}
#let rule = table.hline(stroke: 0.4pt)
#let url = "https://github.com/AveryClapp/Separatrix/tree/main/research/"
#let data = json("numbers.json")
#let d = data.d5
#align(center)[
  #text(size: 22pt, weight: "bold")[When does faster test feedback become\ faster continuous integration?]
  #v(4pt)
  #text(size: 12pt)[Historical regressions, edit entropy and the limits of verdict reuse]
  #v(2pt)
  #text(size: 10pt)[Separatrix research note #h(1em) · #h(1em) #link(url)[Code and observations]]
]
#v(6pt)
#smallcaps[Summary] #h(5pt) We measure two endpoints in a local continuous integration (CI) workload. Reordering tests can shorten the wait for a failure. Reusing a verified result can shorten the wait for a complete verdict. Across four Python regressions, a control-flow heuristic reduced time to first failure by 10.4% relative to collection order but took 4.2% longer than shortest-first. In a separate mixed-language replay, per-component reuse achieved a median 2.35× speedup over full execution across eight transitions. With immutable inputs in memory, repeating an unchanged passing job reached #d.repeat.speed×. The corresponding sequence achieved #d.sequence.speed×. Across 12 commands on four edit traces, individual caching sped up whole sequences 4.15–7.14×. Joint grouping took 9–36% longer. We derive a necessary work budget for a 1,000× target and show why a repeated job alone gives a poor estimate of performance after edits.

= Two clocks for the same change
A reviewer waiting for the first broken assertion can benefit from moving that assertion forward. A reviewer waiting for every test outcome still needs the rest of the suite. Confusing these deadlines makes a strong rank improvement easy to mistake for a comparable improvement in CI time.

Consider a serial runner with fixed startup $L$, ordering cost $A$, and test costs $c_i$ independent of order. Let $pi$ denote a permutation and $k$ the position of its first failure. With a common reporting boundary, the two times are
$ T_"first" = L + A + sum_(j=1)^k c_(pi(j)), quad
  T_"all" = L + A + sum_(i=1)^n c_i. $
If no test fails, set $k=n$. The second sum is invariant to permutation. With independent failures of probability $p_i$, trying $i$ before $j$ costs $c_i+(1-p_i)c_j$ in expectation for the pair. Interchanging the two terms shows that descending $p_i/c_i$ minimizes expected time to the first failure for positive costs. The probability of reaching the suffix is the same either way. This argument requires conditional probabilities that remain stable after preceding passes. A trace distance has no such calibration.

We ask how much observed time a sensitivity score saves (Section 2), which edits permit reuse (Section 3), and when finer compartments repay their lookup cost (Section 4). We also project historical edits onto 12 programs (Section 5). The experimental unit changes from an individual regression to a single constructed job.

#v(7pt)
#block(width: 100%, height: 70pt, stroke: (top: 0.5pt, bottom: 0.5pt))[
  #set text(size: 9pt)
  #for i in range(4) {
    let x = 105pt + 80pt*i
    place(top+left, dx: x, dy: 13pt, line(length: 50pt, angle: 90deg,
        stroke: (paint: luma(if i==3 {10} else {185}), thickness: 0.5pt)))
    place(top+left, dx: x - 4pt, dy: 3pt, [#calc.pow(10,i)×])
  }
  #for (i, (label, speed)) in (("Cold",d.cold.speed), ("Break Click",d.break_one.speed),
    ("Full sequence",d.sequence.speed), ("Repeat parent",d.repeat.speed)).enumerate() {
    let x = 105pt + calc.log(float(speed))*80pt
    let y = 15pt + i*12pt
    place(top+left, dx: 2pt, dy: y, [#label])
    place(top+left, dx: x - 2pt, dy: y + 2pt, circle(radius: 2.3pt, fill: black))
    place(top+left, dx: x + 5pt, dy: y, [#speed×])
  }
]
#text(size: 9.5pt)[*Figure 1.* Median paired D5 speedup on a logarithmic scale. The dark line marks the 1,000× target. The full sequence includes the cold start and both passing repeats.]

#pagebreak()
= Reordering historical regression tests
For each project we pinned the first parent, introducing change and later repair. Identical eligible tests had to pass on parent and repair and fail ordinarily on the change. We retained all four manually selected triples. The 812 test items yielded 11 failing calls. Only Click used an entirely pre-existing contract. Humanize and attrs used repair-era tests. Packaging added two later tests at the end, which disadvantages collection order. We excluded expected failures, Hypothesis-generated tests and two large Cartesian methods in Packaging. The artifact specifies the affected files and full revision IDs.

*Score.* For each item we recorded ordered Python line events in the affected module during the parent test call. Each consecutive pair is an edge, including transitions across calls. The bucket count $b$ preserves 0 through 3, assigns 4 to counts 4–7, 5 to 8–15 and continues geometrically. For edges leaving function $f$ the distance between traces $x$ and $y$ is
$ D_f(x,y) = frac(sum_e abs(b_e(x) - b_e(y)), sum_e max(b_e(x), b_e(y))). $
An empty denominator contributes zero. Average over adjacent collection neighbors, then sum over reached functions whose syntax trees changed. Rank descending, resolving ties by changed functions covered and original order. Adjacency is a proxy for related inputs. No candidate outcome enters the score.

*Design.* Each of seven randomized blocks per project launched seven fresh pytest processes with stop on first failure. Our 196 timings include interpreter startup, collection, ordering and reporting through the failed call. Each observed first failure had to match the earliest known failing item in its permutation. All policies used warm caches. Shortest-first used durations from one untraced parent run. Total and greedy additional coverage used distinct lines. The latter resets after exhausting new lines.

#text(size: 10pt)[*Table 1.* Median milliseconds to first failed report. Parentheses give first failing rank.]
#tab((1fr, auto, auto, auto, auto),
  [Project], [Collection], [Changed functions], [Sensitivity], [Shortest first], rule,
  ..data.history.map(row => row.map(x => [#x])).flatten())
The geometric mean sensitivity / comparator ratios were 0.896 for collection order, 0.986 for random, 0.993 for total coverage, 0.957 for additional coverage, 0.977 for changed functions and 1.042 for shortest-first. The predeclared requirement of at least 10% improvement and majority wins against both collection and changed functions failed. Shortest-first beat sensitivity in all four median comparisons. Adding one profile cost per project raised the estimated ratio to collection order to 2.27.

Removing Packaging cut the collection advantage to 2.6%. In 200 post hoc shuffles per project, sensitivity beat changed-function coverage on rank 188 times for Humanize, 172 for Packaging, 45 for attrs and never for Click. These are simulated positions with fixed failure identities. They provide no additional wall times.

*Interpretation.* On Humanize, moving the first failure from 59th to second saved 4.19 ms. On Click, every item reached changed code. The identical failure position and a 5.86 ms difference illustrate the danger of treating process noise as a scheduling effect. Packaging gave the largest gain over collection order, 73.03 ms, on a suite with both new failing checks placed last.

#pagebreak()
= The cost of an equivalent verdict
We assembled one job from the four component suites and three small controls in C, Rust and JavaScript. Each control computes a square, introduces an incorrect sum, then repairs it. These controls exercise execution paths across toolchains. They contribute no historical bugs. Every dispatch returns an ordered vector of test identities and failures or control outputs. A fresh full run had to agree with each cached vector. We retained one last success per cache slot. A failing slot always ran again.

*Filesystem experiment (D4).* Compare no reuse, one cache for the job, and one per component. Every lookup scans paths, modes and contents. *Snapshot follow-up (D5).* Charge the first capture of each immutable revision to the component policy. Pack names, modes and contents with length framing. Rehash every byte on each dispatch. Validate immutability again after the block. The runner executes from a corresponding frozen directory. Transient mutations violate the contract.

In each experiment, five blocks started empty. We shuffled methods within transitions and timed serial dispatch to complete results inside one resident controller. Preparation, controller startup, client transfer and the external audit are outside the clock. Table 2 reports median times and median paired full / parts ratios. Sequence ratios use within-block totals. D5 followed inspection of D4, with its own full baseline.

#text(size: 10pt)[*Table 2.* Wall time in ms and speedup (×). Left group D4, right group D5.]
#tab((1fr, auto, auto, auto, auto, auto, auto, auto),
  [Transition], [Full], [Whole], [Parts], [×], [Full], [Parts], [×], rule,
  ..data.comparison.map(row => row.map(x => [#x])).flatten())
All runs used macOS on arm64 with CPython 3.12.16. The two passing repeats crossed 1,000× only in D5. The Click change required roughly 190 ms of work, including a fresh process. Repairing all components could reuse Click's earlier successful repair. D4 component reuse beat whole-job reuse by 1.79× over the sequence. Full / parts ratios ranged from 2.23 to 2.48 across D4 blocks and 2.28 to 2.45 in D5.

*Necessary budget.* With baseline time $B$, lookup overhead $H$ and unavoidable remaining time $R$, any serial reuse strategy paying both costs has $S <= B/(H+R)$. Thus $S >= 1000$ requires $H+R <= B/1000$. The D5 Click baseline of 1,106 ms permits about 1.11 ms. Even free lookup cannot rescue an unchanged 188 ms rerun. For a cold, indivisible job requiring all original work, $R=B$ already rules out a universal reuse-only guarantee.

*Uncertainty.* We resampled paired blocks intact across all transitions, enumerating all 3,125 five-block bootstrap draws per experiment. The resulting central 95% percentile intervals span the observed extremes because the sample is small. We use these ranges descriptively. Repeating an edit sequence characterizes local timing variability and provides no new independent projects.

#pagebreak()
= From co-change information to cache boundaries
Let $X$ be a binary vector of input changes at a transition from a warm successful parent. A group $G$ reruns if any member changes. Write $C_G$ for its summed serial execution cost and $h$ for a fixed per-group lookup fee. Under deterministic commands and additive costs, the expected work of a partition $P$ is
$ E(P) = sum_(G in P) (h + C_G q_G), quad q_G = Pr(exists i in G: X_i = 1). $
Linearity of expectation needs no independence between groups. Splitting a group into $A$ and $B$ pays precisely when
$ C_A Pr(B " alone changes") + C_B Pr(A " alone changes") > h. $
To see this, subtract the split cost from the merged cost. Joint changes incur the same execution cost under both layouts. Edits exclusive to one side save the cost of the other side. For two independent equally costly checks of cost $c$ and edit probability $p$, the threshold reduces to $2 c p(1-p)>h$. Splitting has the greatest value at intermediate change rates.

*Information.* Estimate $q_G$ directly by the fraction of training edits touching the group. A comparator retaining only marginal edit frequencies $p_i$ uses $1 - product_(i in G)(1-p_i)$. Among distributions matching those marginals, the independent product has maximum entropy. Indeed its divergence from the joint law, in the direction joint to product, equals $sum_i H(X_i)-H(X) >= 0$. This difference measures dependence in bits. It does not price a mistake. Two groups can have the same dependence and different execution costs.

*Optimization.* For a fixed order allow contiguous compartments. Put $F(0)=0$ and, with $G=(i,j]$, compute
$ F(j)= min_(0 <= i < j) { F(i)+h+C_G q_G }. $
Every feasible final group has a prefix whose optimum can replace that prefix without changing the group. Induction proves optimality. Given interval costs, time is quadratic and auxiliary space linear. For D4 we instead replayed the actual last-success rule for each interval, including failures, and charged eight lookups per group. Exhaustive checks covered all 64 layouts. With ties favoring fewer groups, all blocks chose three groups for fees of 0, 1 and 10 ms, two at 100 ms and one at 1,000 ms.

*Statistical mechanics.* Treat modeled milliseconds as energy. At a positive temperature $tau$ in ms let $w(P)= exp(-E(P)/tau)/Z$, normalized over the $2^(n-1)$ layouts. The mean excess above the minimum is bounded by $tau (n-1) ln 2$. Indeed $⟨E⟩ = -tau ln Z + tau H_"nats"(w)$, the minimum term gives $-tau ln Z <= min E$, and entropy is at most the log layout count. For each suffix, summing over possible first groups weighted by the remaining suffix partition function computes $Z$ in quadratic time given interval costs. We checked this calculation against enumeration. This exploratory distribution diagnoses ambiguity among low-cost layouts. It supplies no permission to skip a changed input.

The layout score depends on the observed frequency of group invalidation. For adjacent checks that always change together, separating them adds a fee without saving execution. Conversely, with zero lookup fee, splitting can only reduce or preserve expected work. These boundary cases give a check on the optimizer.

#pagebreak()
= Cross-domain replay on held-out edits
We extracted the latest 200 first-parent diffs at each pinned repository tip and split them chronologically in half. We ranked paths by training frequency with lexical ties. The top 12 mapped in order to SQL aggregation, JSON transformation, XML parsing, compression, sorting, text aggregation, graph traversal, calendar arithmetic, numerical integration, image filtering, pattern matching and arbitrary-precision arithmetic. Every selected edit advances the corresponding fixture version. We verified all 800 masks independently against Git diffs.

*Execution.* The commands consume deterministic input bytes. A resident Python adapter stores the last successful output for each slot. Reuse requires equal context, arguments, digest and bytes. Each of three randomized blocks contains a cold dispatch, the first 12 nonempty held-out projections and an unchanged repeat. We compared full and cached exit codes and both output streams on every dispatch. All 168 pairs agreed. Timers include hashing and process launches. Neither policy pays for fixture generation.

#text(size: 10pt)[*Table 3.* Median paired speedups. Sequence ranges span three blocks. Entropies of training masks are in bits. Project names identify edit traces only.]
#tab((1fr, auto, auto, auto, auto, auto),
  [Trace], [Sequence (range)], [Edits], [Repeat], [Marginal sum], [Joint], rule,
  ..data.domains.map(row => row.map(x => [#x])).flatten())
All repeats crossed 1,000×. No sequence did. Cold work alone limits the ratio for 14 equally expensive baseline dispatches to 14× if the first must run in full. Edits contributing unequal work explain why counting changed paths alone is insufficient. The mapping assigns the cost of a specific command to each rank and need not match the cost of its originating file.

*Held-out layout analysis.* We calibrated command costs from median cold full runs and evaluated all 100 held-out masks per trace, including empty edits. Table 4 divides predicted-layout cost under those masks by hindsight-optimal cost. The fee is hypothetical. At zero fee singletons were optimal. At 100 ms one group was optimal. Neither fitted model dominated across the intermediate charges.

#text(size: 10pt)[*Table 4.* Ratios to hindsight for 1 and 10 ms fees. Layout entropy uses all 2,048 training layouts at $tau=1$ ms. Maximum entropy is 11 bits.]
#tab((1fr, auto, auto, auto, auto, auto, auto),
  [Trace], [Fee], [Whole], [Singletons], [Independent], [Joint], [Layout bits], rule,
  ..data.models.map(row => row.map(x => [#x])).flatten())

#pagebreak()
#set text(size: 10.6pt)
= Interpretation and limits
*Live grouping check.* After examining the held-out costs we replayed all 168 dispatches under three layouts. We charged planning to each cold start using the earlier calibration and a 1 ms fee for choosing boundaries. No artificial delay was added. Each miss ran the whole affected group. All command outcomes matched the archived evidence. Both fitted layouts lost to individual caching. The result is consistent with overestimating local lookup costs.

#text(size: 10pt)[*Table 5.* Median paired total time relative to one slot per command. Lower is better.]
#tab((1fr, auto, auto),
  [Trace], [Independent / singletons], [Joint / singletons], rule,
  ..data.live.map(row => row.map(x => [#x])).flatten())
The strongest result concerns a narrow execution contract. When a resident worker can verify unchanged deterministic inputs in less than one thousandth of the full time, a three-order-of-magnitude speedup becomes feasible. Real edits remain constrained by the work that must run. Moving from directory walks to resident bytes changed repeat latency substantially while the measured sequence ratio stayed near 2.35×. Restricting reporting to warm repeats would obscure that distinction.

The co-change model addresses a different question. At 1 ms the joint model was within 1% of the best held-out layout on all four traces. At 10 ms its Click cost exceeded hindsight by 11.9%, versus 3.3% for the independent approximation. With only 100 training observations for 4,096 possible masks, plug-in joint entropy can substantially underestimate population entropy. Layout entropy describes the concentration of a chosen model at an illustrative temperature. It is neither sampling uncertainty nor a measurement of physical energy.

*Threats to validity.* Four selected defects cannot establish population effects. Seven timing blocks per defect measure run noise. Future test placement, single-run duration profiles and local startup noise affect ordering. The mixed job combines independent components and three toy programs. The projection includes documentation and configuration changes, ignores paths outside the training selection and assigns costs by rank. A fixed toolchain, deterministic inputs and a resident worker favor reuse. None of these runs measures hosted queue time, concurrent jobs, mutable services, full application builds or artifact restoration. A complete verdict here covers the declared output contract only.

= Related work and reproducibility
Rothermel et al. [1] motivate our total and additional coverage baselines. Elbaum et al. [2] incorporate varying costs and fault severities in prioritization. We measure wall time to one failed report. Ekstazi [3] tracks file dependencies dynamically. Our adapter requires complete declared inputs. The distinction between scheduling and rebuilding follows Mokhov et al. [4]. Our work-budget argument specializes Amdahl's limiting-fraction reasoning [5]. The information and ensemble identities use standard results [6, 7].

#text(size: 9.5pt)[
  1. #link("https://doi.org/10.1109/32.962562")[G. Rothermel et al. Prioritizing Test Cases for Regression Testing. IEEE TSE, 2001.]
  2. #link("https://digitalcommons.unl.edu/cseconfwork/135/")[S. Elbaum et al. Incorporating Varying Test Costs and Fault Severities into Test Case Prioritization. ICSE, 2001.]
  3. #link("https://users.ece.utexas.edu/~gligoric/papers/GligoricETAL15Ekstazi.pdf")[M. Gligoric et al. Practical Regression Test Selection with Dynamic File Dependencies. ISSTA, 2015.]
  4. #link("https://doi.org/10.1145/3236774")[A. Mokhov, N. Mitchell and S. Peyton Jones. Build Systems à la Carte. PACMPL, 2018.]
  5. #link("https://doi.org/10.1145/1465482.1465560")[G. Amdahl. Validity of the Single Processor Approach to Achieving Large Scale Computing Capabilities. AFIPS, 1967.]
  6. #link("https://ocw.mit.edu/courses/6-441-information-theory-spring-2016/5d8f16adc3385c9ff2975b121bd620e4_MIT6_441S16_course_notes.pdf")[MIT 6.441. Information Theory. Course notes, 2016.]
  7. #link("https://www2.oberlin.edu/physics/dstyer/StatMech/book.pdf")[D. Styer. Statistical Mechanics. Chapter 4, Ensembles.]
]
#text(size: 10pt)[*Artifact.* #link(url+"history")[Historical failures] · #link(url+"speed")[Composite job] · #link(url+"domains")[Domain projection] · #link(url+"paper")[Paper source and offline audit]]
