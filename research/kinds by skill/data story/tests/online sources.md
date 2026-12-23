# Online sources for data stories (read 2026-12-23)

The reader is WebFetch. A small model reads the page and writes the answer. It can round, shorten or refuse.

| Source | Opens | Figures as text | Decimals | Few rows | Note |
|---|---|---|---|---|---|
| Our World in Data (OWID) `.csv` | yes | yes | as stored (2 to 8 digits) | `?tab=line&csvType=filtered&useColumnShortNames=true&country=NOR~CHN&time=2011..2025` | best |
| OWID `.metadata.json` | yes | summary only | - | - | unit, definition, source, update date |
| World Bank API | yes | yes | up to 13 | `country/KR/indicator/CODE?date=1960:1989&per_page=40` | XML or JSON |
| NASA GISTEMP `.csv`, `.txt` | yes | yes | 0.01 C | no filter | difference from a base period, not a temperature |
| NOAA CO2 `.csv`, `.txt` | yes | yes | 2 | no filter | Mauna Loa only |
| FRED `/data/UNRATE` | yes | yes | 1 | ask for last N lines | US |
| US BLS API | yes | yes | 1 | `?startyear=2025&endyear=2026` | missing month shown as "-" |
| Eurostat API | yes | yes | 1 (in the one table read) | `?geo=NO&sinceTimePeriod=2010` | keep the flags |
| USGS earthquake API | yes | yes | counts | query words | `/count` gives one number |
| Wikipedia tables | yes | yes | mixed | none; long pages are cut at 100,000 letters | check the cited source |
| IEA data explorer | no (403) | - | - | - | left alone; OWID carries IEA car data |
| UN population data portal API | no (401, wants a token) | - | - | - | left alone |

## Measured error of reading
Same figures asked twice. **0 differences in 299 figures** (no digit differed).

| Table | Figures | How read twice |
|---|---|---|
| Electric car share | 45 | two addresses |
| UK coal, wind, gas | 108 | two year ranges |
| World Bank life expectancy | 30 | JSON, XML |
| NASA yearly temperature | 36 | csv, txt |
| NOAA CO2 | 36 | csv, txt |
| CO2 by country | 32 | two country lists |
| Child mortality | 12 | two year ranges |

Also: 20 figures picked at random were read a third time and matched the files.

Limit: the reader and the page are the same each time. This shows copying is steady. It does not show the source is right.

## Wording that reads best
- `Print the raw lines of this file exactly as they are. Change nothing. No summary.` Exact on short, narrow files.
- If it refuses: `List "code,year,value" only for years 1990, 2000, 2024. Every digit as written.` This always worked here.

What does not give exact digits:
- `What was X each year? Give a short table.` All 30 values came back rounded to 1 decimal.
- A first summary of a long JSON gave 1 decimal and only every tenth year.
- "Print the raw text" on long or wide files is often refused (World Bank JSON, NOAA, UK mix, child mortality).
- Search result summaries. Never type a number from them.

## Traps
- OWID map-type charts: without `tab=line` you get all countries and only the two end years. The country filter seems ignored.
- Electric car share includes plug-in hybrids. It is new sales, not cars on the road.
- Child mortality before 1950 is an estimate. Recent years are models.
- CO2 totals leave out land use, imported goods, international flights and ships.
- Two sources differ for the same fact: Korea 1960 is 53.7567 (OWID) and 53.7976 (World Bank). Never mix them in one line.
- Coal, wind and gas shares do not add to 100.
- Latest years get revised. Eurostat marks breaks in a series (Norway 2014).
- A chart of hand-picked countries is not a "top ten".

## What did not work, and my wrong turns
- IEA 403. UN 401. I did not try to get round either.
- My first share files for the UK came back with every country and two years. I had not added `tab=line`.
- I wrote the number files using the full path. They landed in the other "Tài liệu" folder (accents stored differently). I moved them here. Empty folders may remain there. Use relative paths.
- Wind and gas metadata were not opened.
- Germany, Korea and others in the race were picked by me. I did not rank all countries.

## Files in `numbers/`
`norway cars.json` (45, lines), `child deaths.json` (13, falling dots out of 100), `coal uk.json` (39, three lines), `co2 race.json` (60, race of 10 names, 1990-2024, six uneven years).
