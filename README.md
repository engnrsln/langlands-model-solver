# Langlands Solver Pro

**Our goal is to explain complex data in everyday language and show the scientific basis for each finding.** Mathematics and language models are tools for that purpose.

**English** · [Türkçe](README.tr.md) · [Development roadmap](ROADMAP.md)

Explore mathematical claims and estimate quantities from observations. You can try the examples below offline without an API key. Optional model prompts draw on [constantterm/gln](https://github.com/constantterm/gln). The application does not import its Lean proofs or guarantee that a model follows the framework.

**Educational software.** A model response is a proposal. Local calculations check specific inputs. Lean results apply only to the displayed statement and its assumptions. Numerical examples cannot prove a conjecture.

**Development direction** · The [shared research roadmap](ROADMAP.md) starts with the user's question, data and measurement goals. Planning, estimation and mathematics remain optional capabilities. Current file imports require the format supported by each tool.

## Quick start

Use Python 3.10+ with Tk and a desktop display. On Debian or Ubuntu install `python3-tk` if needed. Run these commands from the project folder. On Windows use `.venv\Scripts\activate` in place of the second command.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python langlands_solver.py
```

The app starts in Turkish. Select **English** at the top right before choosing a goal. At the end of a study, **New study** returns to this screen.

## Explain my data

Select **Explain my data** without typing a question. Choose **Open CSV / JSON**, **Paste table** or **Open example**. The profile shows empty cells and repeated values. This workflow stays local and sends no data to a model.

1. With the [sample table](examples/measurement-reference.csv), select **Review selection** to inspect conversions and exclusions. Select **Approve and calculate** for a median of 250 ms across four of six records.
2. Enter “Compare group means” and select **Suggest calculation**. Check the measurement and group columns and approve again. Group A averaged 150 ms and B averaged 400 ms. The cause is unknown.
3. Select **Show evidence** for the underlying rows. **Save report** writes local JSON including the question, group names and measurements. Select **Recheck report** with the same source file open to repeat the calculation. This checks reproducibility only. It cannot establish source validity or authorship.

**Redacted summary** previews the exact text before saving to a new local text file. It rechecks the calculation against the loaded table. Only fixed phrases, the method and broad row count bands can appear. For example, a time trend can show its direction without dates or readings. If fewer than 10 rows qualify overall or in either comparison group, the finding is withheld. Try the example above to see this safeguard.

Names, IDs, units, notes, filters, group labels, source details and raw values are omitted. Keep the full JSON privately for replay. The text alone cannot reproduce the calculation. Ten rows can describe one person. Check permission and identification risk before sharing, especially across multiple summaries.

**Source details** · Replace the filename with the actual source if needed. Enter the acquisition date as YYYY-MM-DD. Leave unknown usage rights blank. These are user declarations. Check the **ID** column. The review flags differing measurements under the same ID, missing IDs and possible decimal versus thousands separator confusion. The profile lists UTC offsets for ISO timestamps without converting them.

**Unusual values** · For sets of at least eight observations, the inspector flags readings outside the inclusive quartiles by more than 1.5 times the interquartile range. Comparisons screen each group separately. This is a review heuristic. Flagged readings stay in the calculation. Reports include IDs and source metadata. Check for sensitive fields before sharing.

![Local comparison of two groups](docs/en/table.png)

**Scope.** Use UTF-8 tables with a header and comma, semicolon or tab delimiters, or a JSON array of flat objects with matching keys. Limits are 4 MB, 50,000 rows, 100 columns and 500,000 cells. Dots and commas are decimal marks. Omit thousands separators. When omitting the unit column, confirm all values share the same scale. Conversions operate within ms/s/min/h, mg/g/kg, mm/cm/m/km and Wh/kWh/MWh. Other units must match exactly.

### Choosing a calculation

Select **Open example**, leave the question blank and select **Suggest calculation**. The suggestion uses the selected column, scope and measurement protocol. Change it manually or open **Methods** for the rationale and limits of ten calculations. Continue with **Review selection** and **Approve and calculate**.

![Distribution of the example durations](docs/en/distribution.png)

The four eligible readings are 100, 200, 300 and 500 ms. The median is 250 ms. Inclusive linear interpolation gives lower and upper quartiles of 175 and 350 ms. These limits do not predict a future reading.

| Short question | Result |
|---|---|
| `count` | Number of eligible numeric rows. IDs may repeat. |
| `summary` | Mean and median. With two or more readings, inspect how omitting one row at a time affects the mean. The primary calculation retains every eligible row. |
| `distribution` | With at least four readings, show quartiles, distinct value count and up to five tied most frequent repeated values. |
| `ratio of totals` | Requires a positive denominator in the measurement protocol. Compares the pooled rate with equally weighted row rates. |

With no question, the default suggestion is a count for one reading, summary for two or three, and distribution from four onwards. Flagged extremes favor the median. Ambiguous decimal marks, a reference change beyond the limit or an empty selection suspend automatic suggestions. These are starting rules. Review whether the measurements belong together.

### Does the difference hold in new measurements?

The first comparison above is exploratory. The difference between the two means was 250 ms. Suppose you want to know whether B still exceeds A by **more than 200 ms** on new data.

1. After comparing the groups, select **Check on new data**. Enter `>`, `200`, a minimum of `3` per group and `1` planned check. Describe who might be missing and what else could explain the difference. Leave **Subgroup column (optional)** empty for this example.
2. Select **Save plan** before inspecting the second sample. Use **Open new sample** with the [synthetic follow-up](examples/measurement-followup.csv). Review the rule and record count, then select **Approve and check**.
3. A averages 120 ms and B averages 310 ms. The new gap of 190 ms falls 10 ms short. B is still higher but the planned condition was missed. **Save result** stores a separate local file that can contain IDs, readings and subgroup labels.
4. To reproduce the check later, restore the original calculation with the same source and settings, then use **Check on new data**, **Open saved plan**, **Open new sample** and **Recheck saved result**. Keep both source files, the plan and the result.

![Saving a threshold for the next sample](docs/en/followup.png)

Supported checks are the mean, median and difference between two group means with an explicit unit column and target unit, without an additional measurement protocol. Use unique, nonempty IDs from a common system. Overlap blocks the check. An undersized sample or unusable readings within scope leave it inconclusive. To examine differences in group composition, choose a category such as site before saving the plan. Each category must contain enough readings from both groups. A reversal across all categories is flagged.

The local files preserve a rule for replay. They cannot establish when it was chosen or whether the samples are independent. Multiple checks can produce incidental matches. Report all outcomes. The default comparison is descriptive. It provides no proof or causal conclusion.

### Could the group difference be due to the assignment?

Start from **Open example** and **Compare two group means** with no filters. After approving that calculation, use **Check on new data**. For this synthetic exercise, choose `> 200` ms, a minimum of four per group and two planned checks. Record possible dropout and an alternative explanation such as temperature. Leave the other options blank.

1. Select **Review study design**. The exercise assumes complete random assignment with fixed group sizes, assignment before measurement, distinct units without interference, common measurement under original assignment and a prespecified plan. For real data, keep uncertain answers **Unknown**. Selecting a random sample does not guarantee random assignment.
2. Describe what would weaken your explanation. Use **Open assignment list** with [the original groups](examples/assignments.csv). The file must contain only the ID and group columns. The saved plan includes IDs, assignments and notes. Use **Add to plan**, then **Save plan**.
3. Use **Open new sample** with [the outcomes](examples/assigned-readings.csv), then **Approve and check**. Missing, unexpected or reassigned IDs, invalid outcomes or unconfirmed assumptions prevent the assignment test. The application still reports eligible descriptive findings.

![Design declarations with the synthetic assignment list](docs/en/study.png)

B averages 200 ms more than A. That equals the threshold, so the strict condition was missed. Separately, suppose assignment had no effect on any unit. Of 70 equally likely ways to allocate four of eight units to B, two give an absolute difference at least this large. Fisher’s two-sided randomization p-value is 2/70. The Bonferroni-adjusted value for two checks is 2/35. Neither number is the probability that a causal explanation is true.

![Observed threshold and conditional randomization result](docs/en/assignment.png)

The calculation enumerates all allocations for at most 20 units. This simple design uses two fixed-size groups without filters, repeated units, subgroups or other sampling options. The software cannot authenticate the assignment mechanism or the plan date.

### What if entire sites were assigned together?

If schools, teams or sites were assigned as a whole, each source gets one vote in the comparison. In this synthetic exercise, seven readings come from **four sites**. A site stays together in every possible assignment.

1. In **Explain my data**, load [the first table](examples/sites-first.csv), select **Compare two group means** and set **Target unit** to `ms`. Review and approve. Select **Check on new data** and set **Repeated source ID (optional)** to `site`. Leave the baseline blank.
2. Choose `> 6` ms, two sites per group as the minimum and one planned check. Describe potential site closure and different equipment. Open **Review study design**. For this exercise assume the two groups each received two randomly assigned sites, with membership fixed before assignment, no interference between sites, identical measurement and a prespecified plan. Keep uncertain answers **Unknown** for real studies.
3. Describe what could weaken your explanation. Select **Open assignment list** and [the roster](examples/sites-assigned.csv). It contains the record ID, source ID and group. Use **Add to plan**, then **Save plan**. The saved plan includes those identifiers.
4. Use **Open new sample** with [the readings](examples/sites-next.csv), then **Approve and check**. The site means are 2 and 6 ms in A, 9 and 11 ms in B. Their difference is **6 ms**. Giving each row equal weight would give about 7.33 ms and change the threshold decision.

![Frozen site membership and allocation assumptions](docs/en/sites-plan.png)

![Four sites yield six possible assignments](docs/en/sites.png)

Under the assumption of no effect on any unit, two of six possible assignments produce an absolute difference at least this large. This calculation requires two fixed-size groups and complete random assignment of entire sources. It cannot establish the assignment procedure or causation. The test is withheld for unconfirmed conditions or changed membership. Limits are 20 sources, 500 rows, a 100,000-byte roster and a 200,000-byte plan.

### Why is B slower in both regions but faster overall?

In this synthetic example, A has more readings from the slower region W (4 of 6, compared with 2 of 5 for B). Pooling the rows makes B look about **0.67 ms faster**. In each region B takes **2 ms longer**.

1. In **Explain my data**, use **Open CSV / JSON** with [the first table](examples/blocks-first.csv). Choose **Compare two group means**, set **Target unit** to `ms`, then use **Review selection** and **Approve and calculate**.
2. In **Check on new data**, set **Subgroup column (optional)** to `region`. Leave the repeated source blank. Set the threshold to `> 0`, the minimum to two per group in each region and planned checks to one. Note missing sites and equipment differences as concerns.
3. Open **Review study design**. For this exercise assume the design checks hold, including regions fixed in advance and independent random assignment in each region with all allocations preserving group counts equally likely. For real data, leave uncertain answers **Unknown** to withhold the test. Record a reversal within regions as a potential challenge.
4. Use **Open assignment list** with [the original IDs, regions and groups](examples/blocks-assigned.csv), then **Add to plan** and **Save plan**. Use **Open new sample** with [the readings](examples/blocks-next.csv) and **Approve and check**.

![Overall and within-region comparisons](docs/en/blocks.png)

The pooled difference misses the threshold. The separate assignment test weights the regional differences by their shares of units (5/11 and 6/11). If assignment changed no outcome, only one of 10 × 15 possible allocations gives an absolute weighted difference of at least 2 ms. The two-sided p-value of 1/150 depends on the stated design. It cannot establish causation. The limit is 20 assigned units, counting each intact source once when sources are assigned together.

### Does each device count once?

One device sends three readings and another sends one. To describe the average device, give their means equal weight. To describe the average recorded reading, leave the source field blank. The choice affects the answer.

1. In **Explain my data**, use **Open CSV / JSON** with [the first device table](examples/devices-first.csv). Check that **ID** is `id`, select **Mean**, set **Target unit** to `ms`, then **Review selection** and **Approve and calculate**.
2. Select **Check on new data**. Set **Repeated source ID (optional)** to `device` first. Enter `> 5` ms, a minimum of two sources and one check. Note possible bias from offline devices and calibration as another explanation. Leave the confidence interval off for this example.
3. Use **Save plan**, then **Open new sample** with [the second device table](examples/devices-next.csv) and **Approve and check**. Device P averages 2 ms and Q averages 10 ms. The **device average is 6 ms**, above the threshold. Weighting each reading equally gives 4 ms.

![Device means with source rows and the alternative row average](docs/en/devices.png)

This option supports a mean or a difference of two means. Keep a unique row ID and a separate stable source ID such as a site or participant. Different samples must use different sources. Each new source must stay within a single group and subgroup. All thresholds and sample sizes now apply to source means. Individual readings still have to respect any declared measurement bounds. Intervals require independent random sources and a fixed measurement protocol. This cannot account for shared shocks across sources.

### What if a device never reported?

Repeat the device example above. Before saving the plan, select **Check nonresponse**. Suppose an inventory lists three devices and each reading must be between 0 and 10 ms. Confirm that the observed devices each count once in the target population. Enter the population description, **Total sources** `3`, **Lower limit** `0` and **Upper limit** `10`. Save the plan and check the same second file.

The two reporting devices average 6 ms. All three together could average **4 to about 7.33 ms**. The third device must average **more than 3 ms** for the full population to exceed 5 ms. Measuring that device could change the decision.

![Possible population means when one device is missing](docs/en/coverage.png)

Use independently known totals and limits. Never use observed extremes as assumed limits. This range covers possible completions of a finite list, without assuming random sampling. It does not measure the probability of any completion or correct selection bias. The confidence interval option is separate. For two means, enter each group total. The tool identifies where one additional measurement could narrow the range most. For paired changes it distinguishes partially observed sources from entirely absent ones.

### What changed on the same devices?

Use one row per device and phase. Both phases must appear in the new file. The first table establishes the settings. The new table uses different devices.

1. Load [the first sample](examples/paired-first.csv) in **Explain my data**. Select **Compare two group means**, **Group column** `phase` and **Target unit** `ms`. Use **Review selection**, **Approve and calculate** and **Check on new data**.
2. Set **Repeated source ID (optional)** to `device`, then **Baseline for paired changes** to `T0`. Review the direction `T1 − T0`. Choose `> 2` ms, a minimum of two pairs and one check. Record a possible bias and alternative explanation. Leave the confidence interval off. Select **Save plan**.
3. Use **Open new sample** with [the shuffled readings](examples/paired-next.csv) and **Approve and check**. X changed by 2 ms and Y by 4 ms. Their **mean change is 3 ms**. Pairing does not establish what caused the change.

![Paired changes linked to the two rows for each device](docs/en/paired.png)

A missing phase, duplicate phase or invalid reading leaves the comparison inconclusive. No automatic averaging or removal occurs. For a separate synthetic exercise, plan four independent random pairs in advance and assume known reading limits of 0 and 10 ms. Use [the incomplete sample](examples/paired-gaps.csv). Depending on the two missing readings, the sample mean change could range from −1.75 to 3.25 ms. This range describes possible completions of the sample. No confidence interval is issued.

When all pairs are present and sampling conditions hold, the interval uses one difference per independent source. The range of possible differences is twice as wide as the range of individual readings. Paired checks support two phases without subgroup analysis. Saved results use `pairing.estimate` for the decision. The nested row summary retains its original sorted group order.

### How much can the sample tell us?

In **Open example**, choose **Median**, **Review selection**, **Approve and calculate**, then **Check on new data**. For this synthetic exercise, set the expectation to `> 200` ms, the minimum to `6` and the number of checks to `1`. Describe a potential bias and an alternative explanation.

Select **Specify sampling conditions for a confidence interval**. For the exercise, suppose the six new observations are independent random draws from the same population and the count was fixed before sampling. Confirm the three conditions, enter a target population and set **Sample size** to `6`. Use **Save plan**, **Open new sample** with [the second table](examples/measurement-followup.csv), then **Approve and check**.

The sample median is **220 ms**, above 200 ms. The interval for the population median is **100–320 ms**. It includes 200 ms, so the direction remains uncertain. This interval concerns the median of the population. It does not predict the next reading.

![The sample meets the threshold but the interval includes it](docs/en/interval.png)

For real data, leave the option off if any assumption is uncertain. A median uses ordered readings with exact binomial tail probabilities. Means and differences of means require externally known limits on individual readings in the target unit. The Hoeffding bound can span the entire possible range. It covers the overall estimate only.

For `m` planned checks, each two-sided interval uses an error budget of `0.05/m` (Bonferroni). Under the declared design, repeated sampling covers all planned targets together at least 95% of the time. Count the whole family before looking at results. For two checks, six readings no longer suffice for the median interval. Changed sample sizes, invalid readings or breached limits also withhold the interval. The application cannot verify randomization or detect unreported checks.

### What changed over time?

In **Explain my data**, use **Open CSV / JSON** to load [12 synthetic readings](examples/series-readings.csv). Type `trend`, select **Suggest calculation**, then choose `value` under **Measurement** and `date` under **Date column (YYYY-MM-DD)**. Select **Review selection**, **Approve and calculate**, then **Plot**. Select a point to see its source row. **Show evidence** lists the readings and exclusions.

The fitted line rises by about 2.36 units per day. From January 6 to 7 the reading jumped from 15 to 29. Check the conditions on those days before interpreting the jump. Both readings remain in the calculation. The line describes the measured days and does not forecast the next one.

![The orange point shows the end of the unusual change at row 7](docs/en/trend.png)

To compare measurements, try `association` with **Suggest calculation** and choose `load` under **Second numeric column**. Repeat the review and approval. Higher readings generally occur together here (Spearman rank correlation ≈ 0.885). This does not explain why.

Both methods require at least four usable pairs. By default, trends require distinct dates and divide changes by elapsed days, even across gaps. Screening starts at eight intervals. A constant column prevents rank correlation. Use a consistent scale for the second column.

### Does the direction depend on how we measure the trend?

Open [six synthetic readings](examples/trend-comparison.csv) in **Explain my data**. Type `trend`, select **Suggest calculation** and choose `date` under **Date column (YYYY-MM-DD)**. Select **Compare with a second trend method**, then **Review selection** and **Approve and calculate**.

The readings fall from 10 to 6 over the first five days and jump to 30 on March 3. The fitted line rises by **2.57 units per day**, while the median daily change across all 15 date pairs is **−1**. Ten pairs come from the first five days. Each of those ten slopes is −1. Check the March 3 measurement conditions first. Leaving that day out gives −1 for both methods. All six records remain in the main comparison.

![Two directions from six readings](docs/en/comparison.png)

**Plot** shows the least-squares line in dashed blue and the Theil–Sen line in purple. **Show evidence** identifies the middle pair or pairs. For a tie in influence, the first date is suggested and the evidence lists all ties.

![Two fitted lines across the same six dates](docs/en/comparison-plot.png)

Use 4–120 distinct observed days from a single series. **Daily means** applies to both fits. With at least five dates the app omits each date in turn to find the largest absolute shift in the least-squares slope. Missing-day limits apply only to least squares. Neither agreement nor disagreement identifies the correct model, proves a measurement error or predicts what happens next.

### Can more readings on some days reverse the trend?

In **Explain my data**, load [eight readings over four days](examples/repeated-days.csv) with **Open CSV / JSON**. Type `trend` and select **Suggest calculation**. Choose `date` as the **Date column (YYYY-MM-DD)** and enter `ms` for **Target unit**. Select **Daily means**, then **Review selection** and **Approve and calculate**. Use this option only for comparable readings in a single series.

The daily means are 2, 10, 1 and 6 ms. Counting each day once gives a fitted increase of **0.30 ms per day**. Counting all eight readings equally gives a decrease of **1.25 ms per day**. The middle two days each have three readings, so their steep drop gets more weight. Check why those days were sampled more often before interpreting the trend.

![The direction changes when frequently measured days get more weight](docs/en/repeats.png)

Choosing one recorded reading per day yields extreme slopes of −0.10 and +0.70 ms per day. **Show evidence** lists the original rows and the choices attaining both extremes. **Plot** keeps every reading and fits the line to the daily means. At least four distinct observed dates are required. If you also enter daily limits, the missing-day calculation keeps the observed day means fixed. Neither calculation measures statistical confidence or corrects selection bias.

### Could the missing days reverse the trend?

Open [four synthetic readings](examples/daily-gaps.csv). Type `trend`, select **Suggest calculation** and set **Date column (YYYY-MM-DD)** to `date`. Leave **Daily limits (optional)** blank and use **Review selection** and **Approve and calculate**. The four readings rise by about **0.23 units per day** along the fitted line. Three days have no reading.

For this exercise suppose one reading was expected every day and all readings could range from 0 to 12. Enter `0` under **Lower** and `12` under **Upper**, then review and approve again. The full week's slope could range from **−0.21 to +0.64 units per day**. Even the direction is uncertain. Look for February 29 first. Recovering that reading would narrow the range by about 0.43 units per day. March 2 would help equally. Ties go to the earlier date.

![Observed increase and possible change in direction across three missing days](docs/en/gaps.png)

Only days between the first and last included dates count. Use limits in the calculation unit that cover all included readings. Leave them blank if a daily schedule or those bounds cannot be justified. Each missing value can vary freely within the limits. The range describes those scenarios and has no confidence level. **Show evidence** gives the exact endpoints. The plot retains observed readings only. **Save report** records the assumptions for **Recheck report**.

### Measurement protocol and per-row rates

Select **Enter readings** and enter this synthetic example. Use **Save input** to keep the same text for replay, then **Inspect table**.

```csv
distance;hours
1;1
6;3
2;0
```

Choose `distance` as **Measurement** and **Mean** as the calculation. In **Measurement protocol**, enter `km` for the measurement unit, `hours` for the denominator column and `h` for its unit. Select **Apply**, **Review selection** and **Approve and calculate**.

![Measurement unit and denominator](docs/en/protocol.png)

The first two trips have speeds of 1 and 2 km/h. Giving each trip equal weight yields 1.5 km/h. Select **Ratio of totals** to divide total distance by total time. This gives 7/4 = 1.75 km/h and answers a different question. Exclude the third trip with zero duration in both cases. **Show evidence** lists each division.

The protocol is optional. When enabled, supply the measurement unit. A denominator must use one fixed unit across rows. Denominators are never converted. Missing, nonnumeric, zero or negative denominators are listed as exclusions. The limit is 2,000 valid rates. Processing stops if the common denominator of the exact fractions exceeds 1,500 bits.

Sampling, instrument, calibration, rounding, repeats and uncertainty are user declarations. If you measured the same reference before and after, enter both readings and the allowed absolute change in the measurement unit. Exceeding the limit triggers a warning. No correction or confidence interval is inferred from notes. Changing the measurement or units clears the protocol.

**Scope and dates.** Try this local example with **Paste table**.

```csv
team,day,value
A,2025-01-01,10
B,2025-01-02,100
A,2025-01-03,30
A,2025-02-01,80
```

Enter `mean where team is A and day from 2025-01-01 to 2025-01-31` and select **Suggest calculation**. Check **Measurement** is `value`. **Review selection** shows records 1 and 3. **Approve and calculate** gives 20. Change **To** to 2025-02-01 and review again. If you approve the revised scope, the mean becomes 40.

Use one exact text condition (`=` or `!=`) and one inclusive calendar interval, separately or together. Quote labels containing spaces. Values are case-sensitive after trimming. A missing label cannot satisfy an exclusion. Dates must be YYYY-MM-DD. Invalid dates and timestamps are listed separately from dates outside the interval.

Suggestions support short requests for a mean, median, range or comparison of two group means. The measurement column, units and grouping remain your choice. An unmatched request or a changed selection requires confirmation of the displayed scope. Other conditions, relative dates and time zone conversions are unsupported. Only the controls determine the calculation. Reports include the selected conditions and row numbers.

## Start with your question

**Offline** · Enter “I have 20 batches. Can a random sample of 5 estimate the total number of defects?” and select **Suggest a plan**. Select **Use this plan** to open the sampling calculation. Enter the defect counts you measured for each sampled batch.

**With a model** · Configure the provider in **Expert mode**. Try “How much energy will four turbines generate tomorrow?” and select **Ask the model to interpret**. Confirm to send the full question to your selected provider. Review the proposed goal, any claim and excerpts from your input. If the model asks for clarification, add your answer to the original text and request another interpretation.

Select **Correct, suggest an answer** to approve the interpretation and send it with your question for a second, unverified response. Alternatively, select **Use this plan** to open the proposed workflow. The model cannot enter measurements, conditions or experiment results. Matching a quote to your text cannot establish that the model understood its context.

![Sampling suggestion for production batches](docs/en/goals.png)

**Suggest a plan** uses local rules in English and Turkish. If the question is ambiguous, clarify it or select a goal. Numbers in a sentence stay in the question. A tree count alone cannot determine fruit loss. Supply your own scenario probabilities, losses, threshold and starting weight. Review the assumptions before calculating. The original question stays in the local record.

- Enter `n^2 > n` to review the expression and search the integers 1–100 for a counterexample. A finite search cannot establish general validity. For `prime(97)`, review the expression before requesting a separate Lean check.
- Try “BSD” to open the suggested experiment after approval. Supply the actual inputs, assumptions and independent observations yourself. The five templates keep the question separate from the measured data.
- To compare two predictions, select **Compare explanations** and enter `A | 12` and `B | 18` on separate lines. Confirm the same event and units. With **Enter actual outcome**, record 14 to see signed errors of 2 and −4. One observation cannot establish a cause.

Only explicitly approved independent observations from matching series and conditions can update subsequent visibility, forecast and classification calculations. A sample loaded for your question is labeled as practice. Sending data to a model remains a separate choice.

## Compare regional plans

Type a question such as “Which plan reduces electricity and water shortages across two regions?” and select **Compare regional plans**. Select **Inspect example** to load the [synthetic table](examples/regions.csv). Review the data and assumptions, tick the box and select **Compare**. The file stays local. The question provides report context. The calculation uses the criteria below.

![Synthetic two-region comparison](docs/en/regions.png)

With a budget of 20 M, A and B remain. A costs least. B eliminates the electricity shortage for 15 M. Both have a worst water shortfall of 15/105. D costs more than B and leaves a larger power gap. Raise the budget to 25 M and approve again to include C, which closes both gaps. M represents an arbitrary budget unit.

Use **Open CSV / JSON** for your own table. Supply UTF-8 comma-separated CSV with the same header order as the example or a JSON array of objects with the same keys. Include exactly one row per plan, scenario, year, region and resource combination. Keep missing measurements distinct from zero.

| Field | Meaning |
|---|---|
| `plan,scenario,year,region` | Alternative, scenario, four-digit year and region identifier |
| `resource,unit` | Resource and its common unit throughout the table |
| `supply,demand` | Annual supply and demand. Scale to smaller units if necessary to use nonnegative integers. |
| `cost` | Incremental row cost. Count each expense once per plan and scenario using the budget unit and price basis. |
| `links` | Directed annual transfer capacities such as `R2=25;R3=10`. Blank means no outgoing links. |
| `source` | Source, revision or date. Use `synthetic` for examples. |

Each year and resource is balanced independently. After meeting local demand, transfers minimize the aggregate gap over the supplied network. Storage, losses and cross-sector effects are excluded. Regional allocations can be nonunique. The comparison minimizes the maximum scenario cost and each resource's maximum annual unmet share across years and scenarios. Zero demand gives zero unmet share. A plan drops out if a feasible alternative is at least as good in every metric and better in one. No scenario probabilities or policy preferences are inferred.

**Save report** stores the question, input data, source SHA-256, assumptions and results as local JSON. Keep the original table to rerun. Limits are 8 MB, 30,000 rows, 100,000 links, 60 plans, 100 scenarios, 100 years, 200 regions and 30 resources. The model has not been validated on real national data.

## Try a forecast offline

1. Select **Estimate a quantity**. Open the menu under **Which question are you trying to answer?** and choose **What could happen tomorrow?**
2. Select **I have nothing yet, guide me** to load four example scenarios. Each row gives a probability and a loss count. Leave the series name and conditions blank for this exercise, then select **Continue**.
3. For this example, assume that the scenarios cover all possible outcomes and cannot overlap. Select **Yes**, then **Show result**. If you are unsure about real data, **I don't know** lets you continue and flags the assumption for review.

![Forecast showing expected loss of 40 and a 5% chance of exceeding 100](docs/en/forecast.png)

The most likely loss is 10. The probability-weighted average is 40. Only the scenario with a loss of 220 exceeds 100, so the chance of exceeding the threshold is 5%. These numbers depend on the probabilities you supplied.

- Open **Why this result?** to see **Short explanation**, **Show evidence** and **Technical details**. Choose **How can I improve confidence?** for the suggested next action.
- If you have an observation, select **Enter actual outcome**, type the observed loss and select **Save and compare**. For example, 35 gives a difference of −5. Use **Skip step** if the outcome is unknown.
- **Export research record** saves a Markdown summary. **New measurement in this series** reopens the study inputs.

### Other questions in the same menu

| Menu option | What it calculates |
|---|---|
| Average of measurements | Mean and observed range. The range is not a prediction interval. |
| How many are there now? | Observed count and five conditions for treating it as complete. |
| How much is unexplained? | Balance after additions, removals and known losses. A discrepancy can reflect counting error. |
| Estimate a total from a sample | Group means weighted by population size and a suggested group to measure next. |
| Account for hidden items | Observed count divided by visibility, with bounds from the visibility rates. |
| How does a shared event affect risk? | Losses across 10,000 simulations with shared events and group effects. |
| How do conditions affect damage? | A weighted sum using your coefficients. |
| Which class is more likely? | Class probabilities updated with observation likelihoods. |
| How many species might there be? | Observed species and a Chao1 estimate based on rare species. |

### Feedback and privacy

**Save and compare** writes plain text to `~/.langlands-solver/feedback.jsonl`. Both languages share this file. Avoid sensitive inputs. For visibility, scenarios and classification, provide a **Series name** and **Conditions**, confirm the assumptions and opt in to using an independent observation. Reuse the same names, conditions and scenario or class definitions across languages. Example data should stay out of real studies. The app updates local estimates without training a language model.

## Experiment notebook

Select **Experiment notebook** on the goal screen. Use a theorem or formula to predict something you can observe. **These statistics measure reliability across scenarios. A match is not a proof.** Selection bias, measurement errors and missing conditions can all affect the rate.

1. Pick a template. **Load example** fills a practice record that remains excluded from statistics even after edits. Select **New experiment** for a blank form.
2. Enter a theorem name, inputs, independent observations and the measurement method. For A, try curve `[-1,0]` and primes `5,7`. There are 8 points at 5, predicting `5+1−8 = −2`. Enter independent coefficients in the format `5:-2,7:0`. Do not copy the prediction into the observation.
3. Select **Compare prediction and observation**. Review each condition using **Yes**, **No** or **I don't know**. Conditions describe the scope. A numerical match cannot establish them.
4. For a mismatch, optionally choose measurement error, missing condition or counterexample candidate. Leave it unclassified if unsure. Tick **I confirm the outcome and classification** and select **Save experiment**. No model supplies predictions, observations, outcomes or classifications.
5. Open **Statistics** for the theorem, condition, difference and record tabs. Each experiment counts once. Any discrepancy makes the experiment mismatched. Missing requested observations with no discrepancy make it inconclusive. The rate is matches divided by eligible experiments, including inconclusive cases but excluding examples and records awaiting review. Condition rows also count whole experiments. For example, `divides_level@5` groups experiments by the answer for 5, not by the outcome at 5 alone. Keep theorem names consistent.

| Template | Scope of comparison |
|---|---|
| A · Elliptic curve / BSD | Enter short Weierstrass coefficients `[a,b]` or `[a1,a2,a3,a4,a6]`. For short integral models an optional abs(x) limit searches for a point whose double has nonintegral x. This gives rank ≥1 by Nagell–Lutz. An unsuccessful search is inconclusive. A label alone requires manual counts. Enter the order of vanishing at s=1 as analytic rank. Finding fewer independent points is inconclusive. Finding exactly that many still cannot prove an upper bound. |
| B · Galois and automorphic coefficients | Enter coefficients in descending order. For `[1,0,-2]`, degrees are `[2]` at 5 and `[1,1]` at 7. The permutation trace counts linear factors. The standard trace subtracts one. Supply expected traces for other representations. Repeated factors remain inconclusive. |
| C · Zeros and growth | Compare absolute coefficients with a bound such as `2*n^((k-1)/2)`. The nearest index and signed margin are recorded. For zeros, specify normalization, line, tolerance and search method. Numerical deviations remain candidates. |
| D · Motive / variety | Local counts support Weierstrass curves. For curves of dimension 1 the zeta numerator `P(T)=1+c₁T+…` gives `N=q+1+c₁` and a coefficient reciprocity check. For other varieties supply independent expected and observed counts. |
| E · Weight 0 or 1 | Use `[a,b,d]` for a+b√d, e.g. `["1/2","1/2",5]`. For irrational quadratics both trace and norm must be integers. Rational algebraic integers are integers. The notebook also checks membership in a supplied finite trace list. Finite samples cannot establish finite image. |

**Suggest template** checks your question locally for distinctive Turkish or English phrases. You decide whether to open the suggested blank form. Ambiguous questions leave the form unchanged.

For a live comparison choose A in a new experiment. Enter label `11.a1` and primes `2,3,5,7`. Select **LMFDB**, supply newform label `11.2.a.a`, approve the request and review the returned values before adding them. The notebook stores the URLs, retrieval times and selected values. It never infers a correspondence from matching labels or treats the database rank as an independent point search. Record the method separately for any additional manual measurements. Without a point search the rank check remains inconclusive. B, C and E also accept coefficients from an explicitly selected one-dimensional newform. Only the labels are sent. Existing conflicting values are rejected. Start a fresh form to replace imported data.

Under **All records**, use **Export · JSON / CSV** and **Import · JSON / CSV** for trusted notebook snapshots. CSV cells contain JSON values. Imports preserve examples and dependencies, skip exact duplicates and roll back on conflicting IDs. Review before accepting. Values are not recomputed. Limit 8 MB and 10,000 records.

**Monthly history** groups trials by UTC month. Filter by theorem to see matched, mismatched and inconclusive counts in legend order, the denominator and the match rate.

In **Statistics → Dependencies**, select a trial and an earlier supporting experiment. Confirm **Depend on this earlier trial**. Links are explicit. If evidence contradicts an answer, select the answer in the original trial and confirm **Mark answer as refuted**. That trial and every trial depending on it are marked **Needs review**. Historical outcomes stay intact. **Remove refutation** restores eligibility if no other reason for review remains.

The suggestion prioritizes pending reviews, unknown conditions, mismatches, missing observations and finally the least tested group. Counts show how often the issue occurred within the same template and theorem, or the group size relative to all real trials for replication. **Start follow-up** copies the inputs and theorem. Enter fresh observations, sources and answers.

In C set the form to `Riemann zeta` and optionally enter `0.6,14` as the seed. A bounded Newton search compares 35 and 60 digits. Both residuals must be below 1e−25 and the roots agree within 1e−20. Distance above 1e−18 from the critical line flags a numerical candidate only. This check stays inconclusive.

In D, leave the curve blank and enter `FpAffine:[[1,1,1],[-1,0,0]]` for xy=1 or `FpProjective:[[1,1,0,1],[-1,0,2,0]]` for XZ=Y². Each row gives the coefficient then the exponents of one term. Terms sum to zero. Enter independent expected counts. Projective terms must be homogeneous. No automatic smoothness, dimension or zeta inference.

Local calculations support primes up to 2003, polynomials of degree at most 12 and lists of up to 40 primes or field sizes. D also supports non-prime prime powers up to 125. Singular reductions do not yield automatic traces. Labels trigger no network requests. For unsupported cases, **Compare manually** compares the supplied prediction and observation as literal text. Quote fractions in lists.

Each confirmed record is committed atomically to `~/.langlands-solver/experiments.sqlite3`, separate from estimation feedback. Damaged JSON records are counted and skipped. Examples remain visible in the record tab. User data and raw record keys retain their original text.

## Expert mode

Select **Expert mode** to access model settings, formal checks and external data. Select **← Guided mode** to return. User inputs, model replies and raw tool output retain their original language.

For an offline example, select **Edit problem**, enter “Explain the Selberg conjecture and the role of Maass forms.” and select **Find sources**. A match is a reading suggestion. It does not establish support for a claim.

![English expert controls and local source matches for the Selberg example](docs/sources.png)

### Try a model and a local calculation

Choose OpenAI or Anthropic and enter an available model ID and key, or start Ollama with a locally installed model. Custom API sends JSON with prompt and model. It accepts a response or text field, a report object, or newline-delimited response chunks up to 2 MB total. **Test connection** makes a real request.

1. Choose **Edit problem** and enter “For a weight 2 normalized holomorphic cuspidal newform of trivial character, explain the good prime bound at p=7. Use n for p.”
2. **Break down the claim** requests JSON steps with explanations, formulas, claim labels and a conclusion. Malformed responses remain visible as raw text. **History** shows recent excerpts.
3. Set **Parameters** to n=7, k=2 and ε=0.01. Try **Process formula** with `2*n^((k-1)/2)`. The expected bound is approximately 5.2915. **Plot bound** illustrates the formula without checking whether a prime divides the level.
4. **Auto process** evaluates locally. **Formula loop** sends the examples and problem to the selected model for interpretation. **Edit steps** accepts the same JSON format as **Break down the claim**. **Export MD** includes the conclusion and latest loop.
5. Try **LMFDB query** with `11.a1`. **Suggest LMFDB** uses up to three candidate conductors extracted from the problem. **Compare models** sends the problem to two configurations.

Arithmetic supports n, k, epsilon or ε, decimal numbers, parentheses and + - * / ^. Complexity and exponent limits apply. Functions, nested powers, assignments and general LaTeX are unsupported.

## Optional local tools and privacy

- Lean 4 on PATH checks a single small natural-number sum or product such as `2 * 3 = 6` using a generated example and decide. This check says nothing about the rest of the report.
- SageMath on PATH executes local code with your account privileges. Run only trusted code.
- Use trusted endpoints and HTTPS for remote services. Model requests may incur charges. LMFDB receives labels or candidate conductors. Sessions store plaintext problems, history and reports. The API key field is excluded. Treat exported Markdown as untrusted text.
- Run `python -m unittest -v` for offline checks. The local Lean integration test skips when Lean is absent.

## Offline source lookup

Use **Edit problem**, enter “How do Frobenius and Hecke data match?” and click **Find sources**. The local keyword index ranks up to three related definitions. The same reading list is available to **Break down the claim**, **Compare models** and **Formula loop**. Reports and Markdown recompute suggestions from the current problem, including when opening an older session.

The nine English summaries in references.py point to [Challenge.lean at a fixed revision](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean) ([upstream license](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/LICENSE)). They describe proposition definitions and a structure. A separate source index links theorem names to declaration lines. Matching does not check dependencies, establish proofs or verify claims in a model answer. No upstream checkout or network access is needed for Find sources.

## Find a counterexample

This offline tool works without an API key. Enter `n^2 <= 2*n`, choose 1 through 100, and select all integers. The first failure is n=3, where the sides are 9 and 6. Choose primes only to restrict the domain. This filter does not identify primes of good reduction.

- One comparison in n using =, ==, !=, <, <=, > or >=. Use integer literals up to 1000000, +, -, *, /, parentheses and non-nested integer powers 1 through 12. Write 1/10 for a tenth.
- The search uses exact fractions and scans up to 5000 consecutive integers within 1 through 1000000. Division by zero is reported separately. No witness in a finite range gives no general proof.
- Select **Break down the claim** first if you want a combined report. **Find a counterexample** replaces the previous check. Generate result shows the combined report. Export MD also works for a standalone check. Sessions store the input and rerun the local calculation on load. Starting a new analysis clears the check.

## Critique

After selecting **Break down the claim**, select a different model or provider and click **Critique**. Confirm only if you want the selected service to receive the report, including the problem, formulas, interpretation, local check and source suggestions. A review may incur costs and can be incorrect. Distinct model names cannot guarantee independent underlying models. The latest critique is saved with the session and Markdown report. Changing the analysis, interpretation or check clears it.

## Automatic Lean 4 + Mathlib setup

Install Git and make several GB of disk space available. In the desktop app click **Set up Lean** and confirm the download, or use the same installer from the project folder:

```sh
python lean_setup.py
```

The first run uses the network and may take several minutes. If the primary cache fails, setup tries the alternate Mathlib cache and builds missing modules locally, which may take substantially longer. It checks the official Elan 4.5.0 archive against a pinned SHA-256 digest, installs Lean 4.24.0, fetches Mathlib at revision f897ebcf72cd16f89ab4577d0c826cd14afaafc7 and requests the compiled cache for Mathlib.Tactic.NormNum, Mathlib.Tactic.Ring.Basic, Mathlib.Tactic.FieldSimp, Mathlib.Tactic.Linarith and their dependencies. Lake runs upstream build code. Use a trusted network and machine. Supported installer archives cover x86-64 Windows, Linux and macOS, plus ARM64 Linux and macOS.

The managed environment lives in `~/.langlands-solver/lean-4.24.0`. It does not change the shell PATH or global default toolchain. Re-run after an interruption. Completed installations are checked again with a small example. If a previously working installation fails its check, re-run setup to repair it.

After setup, **Lean 4** checks the supplied claim over integers or rationals. Without managed setup the system Lean fallback accepts only small natural sums or products with spaces, e.g. `2 * 3 = 6`. Neither path processes arbitrary model code or validates the entire analysis.


### Integer and rational comparisons and polynomial identities

Run **Set up Lean** once more when upgrading from any release without the number theory modules. This reuses the managed project. Select **Lean 4** and try:

| Input | Scope | Expected outcome |
| --- | --- | --- |
| `0.1+0.2=0.3` | Exact decimal arithmetic | Checked by norm_num |
| `x/3+x/6=0.5*x` | All rational x | Checked by ring1 |
| `1/2=0` | Rational division | Proof fails |
| `n/n=1` | Missing nonzero hypothesis | Unsupported |
| `n != 0 => n/n=1` | All nonzero rational n | Verified under assumptions |
| `n != 0 => n/n=2` | All nonzero rational n | Proof fails |
| `2-5 < -1` | Integer comparison | Checked by norm_num |
| `3^2+1 >= 10` | Integer comparison | Checked by norm_num |
| `(x+y)^2=x^2+2*x*y+y^2` | All integer x and y | Checked by ring1 |
| `(x+y)^2=x^2+y^2` | All integer x and y | Proof fails |

Use +, -, explicit multiplication (*), parentheses and non-nested powers 1–8. Numeric comparisons accept =, ==, !=, <, <=, >, >=. Variables n, x and y are universally quantified in equalities and inequalities. The translator rejects functions, raw Lean code and oversized inputs.

**Domain selection.** A decimal point or division anywhere in a claim selects Lean `Rat` for the entire statement, including all variables. Otherwise it uses `Int`. The generated theorem and successful check report show the domain. Decimal digits are converted directly to exact fractions. Use up to 12 fractional digits and a literal magnitude at most 10^10. Write a leading zero for fractions such as `0.5`.

Division accepts nonzero numeric literals such as `x/(-2)` or individual variables with explicit nonzero conditions. Computed denominators such as `x/(n+1)` and `1/(2-2)` are excluded. Neither floor division nor rounded decimal approximation is inferred. These rules apply to Lean claims. Find a counterexample has its own finite integer domain and syntax.

Generate result and Export MD include the most recent check. Managed checks show the generated theorem, Mathlib revision and Lean axiom output. A failed proof or timeout leaves the claim unverified. Sessions save the input only. After loading, click Lean 4 to recheck. Starting a new analysis clears the claim.

### Inequalities and sign assumptions

Enter a comparison in **Lean 4** or a model step's `claim` field. The generated proof first tries `linarith`, then `nlinarith` for nonlinear expressions. Both tactics can fail on true statements.

| Input | Expected outcome |
| --- | --- |
| `x >= 0, y > 0 => x+y > 0` | Verified under assumptions |
| `x > 0, y > 0 => x*y > 0` | Verified under assumptions |
| `x^2 >= 0` | Verified for all integers |
| `x^2 > 0` | Proof fails, since x can be zero |
| `n > 0 => 1/n > 0` | Verified for positive rationals |
| `n >= 0 => 1/n > 0` | Unsupported because zero is allowed |

Use at most one sign condition per variable, comparing n, x or y with zero using >, >=, < or <=. Unicode ≥, ≤ and ⇒ work too. A variable used as a divisor in an inequality needs an explicit positive sign condition. Numeric division or decimal notation selects rationals for every variable. Conditions are never inferred from surrounding prose.

### Explicit nonzero hypotheses

In **Lean 4** or a step's `claim` field, enter `n != 0 => n/n = 1`. The generated theorem binds n as a rational number and includes the hypothesis `hn : n ≠ 0`. For two denominators use `x != 0, y != 0 => x/y*y/x = 1`. The Unicode form `n ≠ 0 ⇒ n/n = 1` also works.

For identities with variable denominators, give each divisor variable one condition using !=, > or < against zero. The parser rejects duplicate conditions and conditions on variables absent from the statement. The verifier checks the implication. It cannot establish whether the original problem justifies the assumptions. Check them against the problem before relying on a conditional result.

### Automatic checks for model steps

Run **Set up Lean**, then **Break down the claim**. Each step may include a separate `claim` string. The app checks supported claims locally after parsing the model response. For example, try this in **Edit steps**, save and click **Verify steps**:

```json
{
  "steps": [
    {"title":"Expand","content":"Compare coefficients.","status":"unverified","formula":"","claim":"(x+y)^2=x^2+2*x*y+y^2"},
    {"title":"Check a proposed simplification","content":"Test whether the cross term can be dropped.","status":"unverified","formula":"","claim":"(x+y)^2=x^2+y^2"}
  ],
  "conclusion":"Compare the two local results."
}
```

The expected results are **Verified** and **Proof failed**. Each check applies only to its displayed statement and domain. A failed tactic does not establish falsity. The app leaves the model's own status unchanged. Check that the expression actually represents the argument and its hypotheses.

- The verifier accepts the restricted syntax above. It never runs model-supplied Lean code. When the claim is empty, it can use a comparison in the formula field. Free text is excluded.
- Identical claims run once per batch. The limits are 30 seconds per check and 90 seconds per batch. Reports distinguish unsupported syntax, missing setup, timeout, skipped claims and failed checks.
- Export MD includes local evidence. Loading a session or editing steps discards prior local step results. Use **Verify steps** to check again. No provider request is made by that button.

### Natural-number claims

Run **Set up Lean** again to fetch Mathlib.Tactic.NormNum.Prime and ModEq. Try these templates in Lean 4 or a JSON claim. The model cannot supply proof code. Arguments are natural literals from 0 to 9999, except for the indicated universal template. Divisors and moduli must be positive.

| Input | Meaning |
| --- | --- |
| `prime(97)` | 97 is prime |
| `divides(3,12)` | 3 divides 12 |
| `divides(3,12*n)` | 3 divides 12n for every natural n |
| `congruent(17,2,5)` | 17 and 2 agree modulo 5 |
| `remainder(17,5,2)` | 17 divided by 5 has remainder 2 |

Each successful managed check contains the Lean input, toolchain, pinned Mathlib revision, assumptions and axiom listing. Re-run the generated file inside the managed project with `lake env lean Claim.lean` using its private Elan environment. Proof checks use a separate process with time and heartbeat limits. This is not a general sandbox for arbitrary Lean programs.

## Source provenance and evaluation

**Find sources** uses nine curated entries and 327 column-zero theorem declarations in the pinned Challenge.lean. All 327 scanned declaration blocks contain `sorry`. This describes that file only. A placeholder is not a checked proof, and a source match cannot establish the status of other files. The index stores line numbers, identifiers and placeholder flags. To reproduce it, run `python snapshot.py /path/to/gln` on a checkout containing the pinned commit. It does not execute upstream code.

For an already built, trusted Lean project, the following exports JSON lines with the module, location, declaration kind, pretty-printed type, direct dependencies, transitive axioms and Lean version:

```sh
python index_export.py /path/to/project Mathlib.Tactic.NormNum.Prime Nat.Prime Nat.prime_two
```

The exporter uses the project's Lake environment and imports the chosen module. Run only on trusted local projects. The included fixture distinguishes a primitive axiom, a theorem depending on it, a proof by reflexivity and a definition. The gln revision specifies Lean 4.34.1. The managed verifier uses 4.24.0. No compiled gln results are claimed.

### Benchmarks

Run `python benchmark.py` for local retrieval checks or `python benchmark.py --lean` to include six true and six false statements. The query and formula columns are independent regression cases. `python benchmark.py --replies replies.json` accepts a JSON array of raw response strings in case order and counts valid schemas, exact claim coverage and false claims explicitly labeled proven, proved or verified. It does not infer assertions in prose. These are curated regression tests, not a score for a hosted model.

## Desktop exploration

**Typeset formula** translates supported SymPy arithmetic to LaTeX and previews it with Matplotlib MathText. Try `2*n^((k-1)/2)`. No external TeX process is used.

**L-functions** plots the magnitude of the uncompleted Riemann zeta or Dirichlet beta function at s = 1/2 + it. Beta uses the primitive character modulo 4 with values [0, 1, 0, -1]. Choose a range from 0 to 100 and 15–50 working decimal digits, then use Plot or the zoom toolbar. The app computes 161 samples with mpmath zeta or dirichlet and converts the results to floats for plotting. The graph is illustrative. Sampled minima do not certify zeros or their multiplicity.

![Critical line view](docs/critical-line.png)

Cancel discards pending results and stops scheduling subsequent Lean checks in a batch. A running service request or installation can finish in the worker before the next job starts. It may still incur costs. Sage runs have a 60-second timeout and 64 KiB output cap.

### Reproduce the release checks

- Linux desktop or Xvfb with Python 3.12, Tk, SymPy 1.14, Matplotlib 3.10 and mpmath 1.3. Run `xvfb-run -a -s "-screen 0 1440x1000x24" python desktop_check.py` in a clean working directory containing the scripts. It refreshes seven screenshots in `docs/`, `docs/en/` and `docs/tr/`. Use a clean virtual display so other windows do not overlap the captures.
- Run `python live_checks.py LMFDB` to check 11.a1. For providers, run e.g. `python live_checks.py Ollama --model <installed-model>`. OpenAI and Anthropic use OPENAI_API_KEY and ANTHROPIC_API_KEY. Custom API requires --endpoint and optionally SOLVER_CUSTOM_API_KEY. Each provider run sends one fixed prompt and may incur charges. No credentials are stored by the script.
- The offline tests use simulated provider responses and timeouts. Passing them does not establish access to any hosted model.

### External review

`python audit_gln.py /path/to/gln <built-module> <qualified-name> [...]` checks the source revision, toolchain and clean Git status before querying a **trusted, already built** project. It rejects mismatched Lean versions and names. The JSON lines describe the loaded environment. A clean source checkout does not authenticate compiled artifacts or independently replay proofs. No upstream gln build has been validated here.

To evaluate independent judgments, run `python benchmark.py --labels labels.json`. Use a JSON array of objects like `{"query":"Maass forms","lines":[4274]}`. Each list contains acceptable source lines from the curated definition index. An empty list means the reviewer expects abstention. The evaluator reports top-1 precision among returned answers, abstentions on negatives and overall accuracy. Keep the reviewer and data provenance alongside each run.

### Local model regression run

The Ollama adapter requests a JSON schema for **Break down the claim** and **Compare models**. **Test connection**, **Critique** and **Formula loop** still use free text. Model outputs may be incomplete, inaccurate or unrelated even with a valid schema. The desktop checks every parsed step independently.

For a local Ollama instance supporting structured responses, use:

```sh
python collect_replies.py --model smollm2:135m --output replies.json
python benchmark.py --replies replies.json
```

The collector sends twelve short benchmark prompts to the selected local endpoint. It requests exactly one step per example, limits generation to 256 tokens, writes the raw response array incrementally and refuses to replace an existing file. Its prompt and schema ask for unverified labels, so a zero count of false proof labels is not evidence of reasoning accuracy. Check schema validity, exact claim retention and the actual content separately. No personal session data is included.

### Observed local run

Ollama 0.40.26 with SmolLM2 135M F16 (digest prefix 9077fe9d2ae1), Linux CPU, 1024-token context. The same twelve benchmark prompts were used once per configuration. Settings differed in more than one respect, so the difference cannot be attributed to a single parameter.

| Configuration | Valid reports | Exact claim retained in parseable JSON |
| --- | ---: | ---: |
| Initial free-text generation | 0/12 | 1/12 |
| Single-step schema, temperature 0.2, 256-token output cap | 12/12 | 12/12 |

Some structurally valid answers copied example text or made mathematical errors. The model described 91 as prime. The Lean test fails to establish `prime(91)`, and 7 × 13 gives an explicit counterexample. No accuracy claim follows from structural validity. The desktop allows multiple steps, so these single-step rates do not predict its general performance.

### Results statement lookup

Use **Edit problem** to enter `Where is GeneralLinearForms.Main.Laplace used?`, then select **Find sources**. Exact qualified names are matched to textual occurrences in the 29 declarations in the Results namespace. Each match links to a source range and lists lines containing quantifiers or arrows. These are navigation hints. Not every arrow is a mathematical hypothesis. Names that Lean resolves through abbreviations, projections or inference may be absent from the text.

Rebuild with `python clause_index.py /path/to/Challenge.lean`. The script checks the pinned source digest before replacing the index. The independent [apolloh0 clause table](https://github.com/apolloh0/gln-statement-check/blob/99812220a9c3d614ef35dca7ef51dac3308aa38c/gln-headline-clauses-by-dependency-size.csv) provided the regression labels. Its Challenge.lean has the same Git blob as the pinned gln copy. Download the raw CSV with original line endings and run `python evaluate_clauses.py /path/to/table.csv`.

For the source-only baseline on 259 externally supplied qualified names, 256 returned the exact expected theorem set. Three had no match. Precision among returned top results was 256/256 and overall exact-set agreement was 256/259 (98.84%). The external labels are mechanical source associations. This benchmark does not establish expert relevance for natural-language questions or mathematical correctness.

Lookup checks each qualified name separately. If a name does not occur explicitly, lookup checks the exported Lean types. For example, `LocalLanglandsTheory.Datum.IsLanglands` appears through field notation in the source. The type of `Results.grandRiemann` includes it via `type_of%`. The report links that wrapper under the originating statement. The previous lookup counted the wrapper separately and matched 258/259 expected sets. Grouping inherited references gives 259/259 on this development table. This score measures identifier retrieval only. It cannot establish relevance on unseen human questions or verify a theorem.

### External verification records

[Andrew Sutherland's MIT record](https://math.mit.edu/~drew/gln/) dated 2026-12-30 15:40 UTC lists six passed checks and two without a verdict. The comparator used a changed allocator setting. [The comparison to the pinned revision](https://github.com/constantterm/gln/compare/2e2c0bfdd88ec0fd0bc137d3b503558aeb2d7474...9924a353b78b2920c20fdf585ae0e302d6206451) shows only README.md changed. These checks address formal statements. Whether the statements express the intended mathematics remains a separate question.

To inspect the [challenge export](https://math.mit.edu/~drew/gln/exports/Results-challenge.ndjson.zst) as data, install zstd and run `python inspect_challenge.py /path/to/Results-challenge.ndjson.zst`. The tool checks the published SHA-256 digests of both compressed and uncompressed data and traverses the type and body expressions separately. It reports direct constants and direct occurrences of sorryAx in each selected statement body. It does not load upstream Lean code, follow transitive proof dependencies or replay the separate solution export.

The included `challenge_metadata.json` was generated with the preceding inspector from 19,009,484 expression records. All 29 requested declarations were found with direct sorryAx references in their challenge bodies. The public MIT index matched all 29 names and source lines. Its solution export is a separate artifact. These placeholder flags describe the comparison targets, not the proof implementations.

### Desktop ZIP

Run `python package_desktop.py --smoke` on the target OS to build a ZIP in `dist/` and test both notebook languages from a temporary extraction. Use a desktop session or Xvfb. Extract the ZIP, install the dependencies above and run `python langlands_solver.py`. Launchers are `start.cmd` on Windows, `start.command` on macOS and `start.sh` on Linux. Python, Tk, Lean and credentials are not bundled.

### Blind relevance review

Run `python review_questions.py > review.json` in a UTF-8 shell. An independent reviewer can inspect the nine linked definitions without seeing retrieval ranks. Fill in reviewer and provenance, then replace each null with acceptable line numbers or an empty array for abstention. Use `python review_questions.py --score review.json` to report top-one precision, negative controls and mean reciprocal rank at three for positive queries. Self-reported provenance cannot establish independence.

### From observations to a test

Type “find a pattern” and choose **Suggest a plan** then **Use this plan**. Enter a question with units, 4–100 ordered measurements and the number of future observations (1–10). **Generate proposals** freezes the training values. Choose a constant difference, constant second difference, ratio or repeating block if offered. Only exact fits qualify. Enter unused observations, name the source and confirm the separation. A series starting with `1 4 9 16 25` predicts 36 by constant second differences. A new observation of 37 leaves a gap of 1.

In **Statistics → Differences**, select a mismatch. **Review conditions** starts a fresh check. An unanswered question takes priority. Otherwise an earlier match with identical inputs and predictions may suggest a condition. Adding a new question requires confirmation. Causes and answers remain yours to assess.

For `x > 0, y > 0 => x*y <= 5`, approve the integer search from −10 to 10. The first counterexample minimizes the sum of absolute coordinates, then uses lexicographic order. The search abstains on extra free-text conditions. Under **Dependencies**, select **Dependency graph** to follow evidence to dependent trials. Click a node to see its method and conditions.

**Statistics → All records → Compare rules** groups named trials with the same template, common inputs and supplied observations. For example, record two different coefficient bounds on one form. Review the conditions for each rule separately. Examples, pending reviews, manual fallbacks and inconclusive trials are excluded.

Run `python research_metrics.py` for a read-only report. Use `--ledger` and `--feedback` for alternate paths. The earliest two thirds of eligible trials select a group. Compare its subsequent mismatch frequency with the first group, checking both denominators. This retrospective diagnostic cannot establish the effect of choosing a measurement. For previously issued threshold forecasts the report gives Brier loss (lower is better) and observed frequencies in ten probability bins with 95% Wilson intervals. Only populated bins appear. User-confirmed independence and accurate timestamps matter. Missing cohorts yield null scores.

If a supported inequality fails, the managed Lean checker can try explicit nonnegative squares once within the remaining time. The statement and premises stay identical. Check the attempt list, generated source and axiom report. A failed tactic does not disprove the statement.

In **Statistics → All records**, select a saved trial and choose **Replay calculation**. New records carry the local-v1 input version. Replay compares the prediction, observation, outcome and differences and leaves the original unchanged. External values are reused offline. This does not remeasure the data, recheck assumptions, authenticate sources or restore older software. Records without a version remain available for inspection.
