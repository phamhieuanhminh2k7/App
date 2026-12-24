# Checked facts for four map stories

Data and route points: `facts.json`. All points are [longitude, latitude]. "Summary" = seen only in a search tool's summary, page not opened.

## 1. The detour round Africa
- [PAGE SAYS] Shanghai to Rotterdam: Suez 10,600 nmi, about 27 days; Cape 13,800 nmi, about 35 days; 16 knots, no port calls (Suez about 35 days with calls). https://porteconomicsmanagement.org/routing-options-shanghai-rotterdam/
- [WORKED OUT] 19,631 km against 25,558 km (nmi x 1.852): +5,926 km, +8 days.
- [PAGE SAYS] Canal 193.3 km, opened 17 November 1869. https://en.wikipedia.org/wiki/Suez_Canal
- [PAGE SAYS, summary] 12 to 15% of global trade in 2023. https://unctad.org/news/red-sea-black-sea-and-panama-canal-unctad-raises-alarm-global-trade-disruptions
- Disagreements: other pages say about 8% (seaborne), 10%, 12%, 15%. The extra time is given as 7-10, 7-14 or 10-14 days. Say "about 6,000 km and over a week more".
- [FROM MEMORY] Route points. Their length is [WORKED OUT] 19,595 km (matches), Cape 26,353 km (3% over the page). Not tested against a coastline: check on the drawn map that no segment crosses land.

## 2. The border that jumped west
- [PAGE SAYS] 386,418 km2 (1919-39) to 312,679 km2; lost about 179,000 in the east; got Danzig, southern East Prussia, Pomerania, Neumark, Silesia, Szczecin. https://en.wikipedia.org/wiki/Territorial_changes_of_Poland_immediately_after_World_War_II
- [PAGE SAYS, summary] Gained about 101,000 km2 (Institute for Western Affairs: 103,788; lost 179,649). Western border moved over 200 km (another: 200-300). https://iz.poznan.pl/azzip/en/?p=16 (now 404)
- [WORKED OUT] The middle of the country moved about 230 km, a little north of due west (centroids of my two outlines). Their areas, 387,620 and 311,902 km2, agree with the published ones within 0.4%.
- [PAGE SAYS] Germans fled or expelled by 1950: about 8.1 million, about 7 million from former German lands (West German figures). https://en.wikipedia.org/wiki/Flight_and_expulsion_of_Germans_from_Poland_during_and_after_World_War_II . Another summary figure: 3,155,000 "expelled" by 1950 (narrower count). Say "millions".
- [PAGE SAYS] Poles moved from the Soviet republics 1945-46: about 1.167 million. https://en.wikipedia.org/wiki/Polish_population_transfers_in_1944%E2%80%931946
- [PAGE SAYS] 1945 eastern border roughly the Curzon line (5-8 km departures), Lwow left out. https://en.wikipedia.org/wiki/Curzon_Line
- [PAGE SAYS] Oder-Neisse border 472 km. https://en.wikipedia.org/wiki/Oder%E2%80%93Neisse_line
- [FROM MEMORY] 65-point 1937 outline (before Trans-Olza, 1938), Oder-Neisse, eastern and southern lines. Sokal was Polish and Ustrzyki Dolne Soviet until 1951: do not use today's border.

## 3. Maps lie about size
Areas in km2 [PAGE SAYS], https://en.wikipedia.org/wiki/List_of_countries_and_dependencies_by_area : Russia 17,098,246; Antarctica 14,200,000; China 9,596,960; USA 9,525,067; Brazil 8,510,346; Australia 7,741,220; India 3,287,263; Algeria 2,381,741; DR Congo 2,344,858; Greenland 2,166,086. Africa about 30.3 million (https://en.wikipedia.org/wiki/Africa; others 30.37). China and USA swap places depending on how water is counted.
- [PAGE SAYS] Area factor 1/cos^2(latitude): 11.7 at 73 N. Africa about 14 times Greenland but drawn about the same. https://en.wikipedia.org/wiki/Mercator_projection
- [WORKED OUT] At 60 N 4x, 70 N 8.55x, 72 N 10.47x, 83 N 67x. No single "times bigger": say "more than ten times" for the middle of Greenland.
- [WORKED OUT] True: Africa 14x Greenland; Algeria and DR Congo each bigger than Greenland; Africa bigger than USA+China+India together (22.4 million); Australia 3.6x and Brazil 3.9x Greenland; Africa 1.8x Russia.

## 4. The longest flight
All from https://en.wikipedia.org/wiki/Singapore_Airlines_Flights_23_and_24 unless named.
- [PAGE SAYS] Great circle 15,349 km; A350-900ULR since January 2021 (launched November 2020 with the A350-900).
- [PAGE SAYS] SQ24 Singapore to New York: usually Pacific, about 17,250 km. SQ23 New York to Singapore: usually polar, sometimes Atlantic (16,500 km).
- [PAGE SAYS, summary] SQ24 17h58-18h40; SQ23 about 18h55. https://www.flight.info/SQ24 , https://www.flightsfrom.com/JFK-SIN . Say "about 18 to 19 hours"; which is longer on a given day varies. Summaries also contradicted each other on SQ23's usual way.
- [PAGE SAYS, summary] A 2020 polar flight reached about 87 N (Flightradar24; its page refused us).
- [WORKED OUT] Shortest way: north over Asia, to 87.5 N at about 18 E, about 280 km from the pole, then south over Greenland/Canada side. Length 15,340 km on a sphere. Points in `great_circle`.
- [FROM MEMORY] `pacific_illustration` is a sketch, not a tracked flight.

## My wrong turns
- A first summary said SQ23 goes over the Pacific and Alaska, as its own inference; I did not use it.
- Tried the Flightradar24 article (403) and the Institute page (404); those figures stay marked as summaries.
- Long Wikipedia pages were read only in their first part.
- I had no coastline data, so the ship's points are unproven against land.
