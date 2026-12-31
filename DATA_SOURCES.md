# Source and measurement contract

[Elia Transmission Belgium SA · ODS201](https://opendata.elia.be/explore/dataset/ods201/) publishes actual generation in the Belgian control area. The [catalogue](https://opendata.elia.be/api/explore/v2.1/catalog/datasets/ods201) describes daily updates and 15-minute averages. On 31 December 2026 the earliest and latest records returned by sorting datetime were 2019-12-31 23:00 and 2026-12-30 05:00 UTC. These bounds do not establish continuous coverage.

The [Elia Open Data Licence](https://opendata.elia.be/pages/licence/) specifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode), Belgian law and Brussels jurisdiction. Retain the attribution, source and licence links and identify changes. This report converts and aggregates readings, with no endorsement implied. No raw records are published.

## Retrieval and grain

Each request covers [Monday, next Monday) in Brussels, converted to UTC. The records endpoint supplies total_count with limit=1. Twelve time partitions replace offset pagination. Each CSV export requests all rows in that partition only. Row counts must match, even on clock changes. A truncated file, malformed header, empty response or exhausted retry budget aborts the build.

Each datetime is an interval start. Only resolutioncode PT15M is accepted. A row represents the intersection of fueltypepublication and fueltypeentsoe. The reviewed mapping is in scripts/analyze.py. Water includes Hydro Pumped Storage and Hydro Run-of-river and poundage. Other includes Waste and Other. The other eight categories have one component each. Each row contributes once. New mappings require review.

## What coverage means

In the 5 October–27 December 2026 extraction all 96,816 rows were present across 8,068 quarters. Of these, 90,764 had numeric generatedpower. Hydro Pumped Storage had 5,319 blanks and Wind Offshore 733. No assumption is made about their cause. A zero is a reading. A blank is unknown.

- Require every expected timestamp and all twelve pairs, without duplicates. There are 668, 672 or 676 intervals per civil week. Reject negative or infinite values, unexpected timestamps and unrecognised classifications.
- Require 100% readings for the other ten series. Show their combined generation separately for a fixed, fully measured scope. Require some data for both sparse series each week and each day of the headline week. This is a minimum availability rule for observed sums, not evidence of full production.
- Integrate each available MW value over 0.25 hours and divide MWh by 1,000. Add observations by local day and week. No interpolation or zero filling. Only 100% numeric coverage supports an exhaustive total. Shares use observed wind and solar divided by all observed generation including storage. Missingness can affect both the numerator and denominator, daily comparisons and week-over-week changes.
- Skip trailing weeks failing availability checks, display the actual end date and age, and require at least two consecutive eligible weeks. An internal gap fails the build. A completely empty API response always fails. The browser flags delays beyond seven days using Brussels dates.

The series measures generation including storage output. It does not measure consumption, net supply, installed capacity or total renewable share.
