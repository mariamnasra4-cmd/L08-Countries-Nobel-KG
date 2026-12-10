# Graph Report - kg-b  (2026-12-10)

## Corpus Check
- Corpus is ~7,734 words - fits in a single context window. You may not need a graph.

## Summary
- 483 nodes · 1177 edges · 33 communities (27 shown, 6 thin omitted)
- Extraction: 80% EXTRACTED · 20% INFERRED · 0% AMBIGUOUS · INFERRED: 233 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Physics Laureates & Major Hubs
- Chemistry Laureates & Israel
- US & Economic Sciences Laureates
- Nobel Scraper & Builder Script
- ByCountry Sheet & Single Nations
- Literature & European Laureates
- Peace Prize Laureates & Orgs
- Physiology or Medicine Laureates
- United Kingdom Laureates
- Japan & Chemistry/Physics Hubs
- Country Matching Verification UI
- South Asia & South Africa
- Workbook Structure & Wiki Sources
- Belarus & Ukraine Peace Laureates
- Australia Medicine Laureates
- Norway Neuroscience & Literature
- Liberia & Yemen Peace Laureates
- Innate Immunity Medicine Laureates
- DR Congo & Iraq Peace Laureates
- Parasite Therapy Medicine Laureates
- Touch & Temperature Medicine Trio
- Immune Tolerance Medicine Trio
- Oxygen Sensing Medicine Trio
- South Korea Laureates
- Vesicle Transport Medicine Trio
- Circadian Rhythm Medicine Trio
- Gene Targeting Medicine Trio
- Colombia Peace Laureate
- Finland Peace Laureate
- Kenya Peace Laureate
- Venezuela Peace Laureate
- Netherlands & OPCW
- Tunisia National Dialogue Quartet

## God Nodes (most connected - your core abstractions)
1. `United States` - 174 edges
2. `Sheet: ByCountry` - 87 edges
3. `Physics` - 73 edges
4. `Chemistry` - 70 edges
5. `Physiology or Medicine` - 67 edges
6. `Economic Sciences` - 58 edges
7. `United Kingdom` - 45 edges
8. `Peace` - 39 edges
9. `Literature` - 28 edges
10. `Japan` - 26 edges

## Surprising Connections (you probably didn't know these)
- `nobel.xlsx` --references--> `Sheet: ByCountry`  [EXTRACTED]
  graphify-out/converted/nobel_622da880.md → graphify-out/converted/nobel_622da880.md  _Bridges community 12 → community 4_
- `Sheet: ByCountry` --references--> `Australia`  [EXTRACTED]
  graphify-out/converted/nobel_622da880.md → graphify-out/converted/nobel_622da880.md  _Bridges community 4 → community 14_
- `Sheet: ByCountry` --references--> `Austria`  [EXTRACTED]
  graphify-out/converted/nobel_622da880.md → graphify-out/converted/nobel_622da880.md  _Bridges community 4 → community 5_
- `Sheet: ByCountry` --references--> `Bangladesh`  [EXTRACTED]
  graphify-out/converted/nobel_622da880.md → graphify-out/converted/nobel_622da880.md  _Bridges community 4 → community 6_
- `Sheet: ByCountry` --references--> `Belarus`  [EXTRACTED]
  graphify-out/converted/nobel_622da880.md → graphify-out/converted/nobel_622da880.md  _Bridges community 4 → community 13_

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Six Nobel Prize Categories** — graphify_out_converted_nobel_622da880_physiology_or_medicine, graphify_out_converted_nobel_622da880_physics, graphify_out_converted_nobel_622da880_chemistry, graphify_out_converted_nobel_622da880_peace, graphify_out_converted_nobel_622da880_literature, graphify_out_converted_nobel_622da880_economic_sciences [EXTRACTED 1.00]
- **nobel.xlsx Workbook Sheets** — graphify_out_converted_nobel_622da880_sheet_bycountry, graphify_out_converted_nobel_622da880_sheet_laureates, graphify_out_converted_nobel_622da880_sheet_bycategory, graphify_out_converted_nobel_622da880_sheet_sources [EXTRACTED 1.00]
- **Peace Prize Organizations Without Single-Country Listing** — graphify_out_converted_nobel_622da880_united_nations, graphify_out_converted_nobel_622da880_international_atomic_energy_agency, graphify_out_converted_nobel_622da880_grameen_bank, graphify_out_converted_nobel_622da880_intergovernmental_panel_on_climate_change, graphify_out_converted_nobel_622da880_european_union, graphify_out_converted_nobel_622da880_international_campaign_to_abolish_nuclear_weapons, graphify_out_converted_nobel_622da880_world_food_programme [EXTRACTED 1.00]
- **Cross-Workbook Country Alignment and Verification Flow** — docs_screenshots_step04_country_matching_png_nobel_xlsx_bycountry, docs_screenshots_step04_country_matching_png_countries_xlsx_info, docs_screenshots_step04_country_matching_png_country_name_normalization, docs_screenshots_step04_country_matching_png_country_alignment_verification, docs_screenshots_step04_country_matching_png_nobel_xlsx_sources [EXTRACTED 1.00]

## Communities (33 total, 6 thin omitted)

### Community 0 - "Physics Laureates & Major Hubs"
Cohesion: 0.05
Nodes (77): Adam Riess, Alain Aspect, Albert Fert, Alexei Abrikosov, Alice Munro, Andre Geim, Andrea M. Ghez, Anne Carson (+69 more)

### Community 1 - "Chemistry Laureates & Israel"
Cohesion: 0.06
Nodes (63): Aaron Ciechanover, Ada Yonath, Akira Yoshino, Alan J. Heeger, Alan MacDiarmid, Alexey Ekimov, Arieh Warshel, Avram Hershko (+55 more)

### Community 2 - "US & Economic Sciences Laureates"
Cohesion: 0.09
Nodes (58): Abhijit Banerjee, Alvin E. Roth, Ben Bernanke, Bengt R. Holmström, Christopher A. Pissarides, Christopher A. Sims, Claudia Goldin, Clive Granger (+50 more)

### Community 3 - "Nobel Scraper & Builder Script"
Cohesion: 0.07
Nodes (17): build_by_category(), build_laureates_2000_plus(), clean_name(), clean_text(), extract_wiki_slug(), fetch_html(), load_reference_countries(), main() (+9 more)

### Community 4 - "ByCountry Sheet & Single Nations"
Cohesion: 0.07
Nodes (31): Abiy Ahmed, Algeria, Argentina, Azerbaijan, Brazil, Bulgaria, Chile, Costa Rica (+23 more)

### Community 5 - "Literature & European Laureates"
Cohesion: 0.09
Nodes (30): Anne L'Huillier, Annie Ernaux, Austria, Aziz Sancar, Bob Dylan, Elfriede Jelinek, Ferenc Krausz, France (+22 more)

### Community 6 - "Peace Prize Laureates & Orgs"
Cohesion: 0.10
Nodes (26): Al Gore, Bangladesh, Barack Obama, China, Dmitry Muratov, Egypt, European Union, Ghana (+18 more)

### Community 7 - "Physiology or Medicine Laureates"
Cohesion: 0.14
Nodes (24): Andrew Fire, Arvid Carlsson, Charles M. Rice, Craig Mello, Drew Weissman, Eric Kandel, Françoise Barré-Sinoussi, Gary Ruvkun (+16 more)

### Community 8 - "United Kingdom Laureates"
Cohesion: 0.16
Nodes (18): Abdulrazak Gurnah, Angus Deaton, David J. Thouless, Doris Lessing, Duncan Haldane, H. Robert Horvitz, Harold Pinter, John M. Kosterlitz (+10 more)

### Community 9 - "Japan & Chemistry/Physics Hubs"
Cohesion: 0.17
Nodes (18): Akira Suzuki, Ei-ichi Negishi, Hiroshi Amano, Isamu Akasaki, Japan, Jordan, Kazuo Ishiguro, Makoto Kobayashi (+10 more)

### Community 10 - "Country Matching Verification UI"
Cohesion: 0.43
Nodes (6): countries.xlsx Info Sheet, nobel.xlsx ByCountry Sheet, nobel.xlsx Sources Sheet, Step 04 Country Matching Terminal Screenshot, Tibet, Yugoslavia

### Community 11 - "South Asia & South Africa"
Cohesion: 0.29
Nodes (7): India, J. M. Coetzee, Kailash Satyarthi, Malala Yousafzai, Navi Pillay, Pakistan, South Africa

### Community 12 - "Workbook Structure & Wiki Sources"
Cohesion: 0.52
Nodes (7): ../kg-a/countries.xlsx (Info sheet), nobel.xlsx, Sheet: ByCategory, Sheet: Laureates, Sheet: Sources, Wikipedia: List of Nobel laureates, Wikipedia: List of Nobel laureates by country

### Community 13 - "Belarus & Ukraine Peace Laureates"
Cohesion: 0.47
Nodes (6): Ales Bialiatski, Belarus, Centre for Civil Liberties, Memorial, Svetlana Alexievich, Ukraine

### Community 14 - "Australia Medicine Laureates"
Cohesion: 0.47
Nodes (6): Australia, Barry Marshall, Carol W. Greider, Elizabeth Blackburn, Jack W. Szostak, Robin Warren

### Community 15 - "Norway Neuroscience & Literature"
Cohesion: 0.60
Nodes (5): Edvard Moser, John O'Keefe, Jon Fosse, May-Britt Moser, Norway

### Community 16 - "Liberia & Yemen Peace Laureates"
Cohesion: 0.60
Nodes (5): Ellen Johnson Sirleaf, Leymah Gbowee, Liberia, Tawakel Karman, Yemen

### Community 17 - "Innate Immunity Medicine Laureates"
Cohesion: 0.67
Nodes (4): Bruce Beutler, Jules A. Hoffmann, Luxembourg, Ralph M. Steinman

### Community 18 - "DR Congo & Iraq Peace Laureates"
Cohesion: 0.50
Nodes (4): Democratic Republic of the Congo, Denis Mukwege, Iraq, Nadia Murad

### Community 19 - "Parasite Therapy Medicine Laureates"
Cohesion: 0.67
Nodes (4): Ireland, Satoshi Ōmura, Tu Youyou, William C. Campbell

### Community 20 - "Touch & Temperature Medicine Trio"
Cohesion: 0.67
Nodes (3): Ardem Patapoutian, David Julius, Lebanon

### Community 21 - "Immune Tolerance Medicine Trio"
Cohesion: 1.00
Nodes (3): Fred Ramsdell, Mary E. Brunkow, Shimon Sakaguchi

### Community 22 - "Oxygen Sensing Medicine Trio"
Cohesion: 1.00
Nodes (3): Gregg L. Semenza, Peter J. Ratcliffe, William Kaelin Jr.

### Community 23 - "South Korea Laureates"
Cohesion: 0.67
Nodes (3): Han Kang, Kim Dae-jung, South Korea

### Community 24 - "Vesicle Transport Medicine Trio"
Cohesion: 1.00
Nodes (3): James E. Rothman, Randy W. Schekman, Thomas C. Südhof

### Community 25 - "Circadian Rhythm Medicine Trio"
Cohesion: 1.00
Nodes (3): Jeffrey C. Hall, Michael Rosbash, Michael W. Young

### Community 26 - "Gene Targeting Medicine Trio"
Cohesion: 1.00
Nodes (3): Mario Capecchi, Martin Evans, Oliver Smithies

## Knowledge Gaps
- **29 isolated node(s):** `Argentina`, `Lithuania`, `Mexico`, `Algeria`, `Chile` (+24 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 54 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `United States` connect `US & Economic Sciences Laureates` to `Physics Laureates & Major Hubs`, `Chemistry Laureates & Israel`, `ByCountry Sheet & Single Nations`, `Literature & European Laureates`, `Peace Prize Laureates & Orgs`, `Physiology or Medicine Laureates`, `United Kingdom Laureates`, `Japan & Chemistry/Physics Hubs`, `Australia Medicine Laureates`, `Norway Neuroscience & Literature`, `Innate Immunity Medicine Laureates`, `Parasite Therapy Medicine Laureates`, `Touch & Temperature Medicine Trio`, `Immune Tolerance Medicine Trio`, `Oxygen Sensing Medicine Trio`, `Vesicle Transport Medicine Trio`, `Circadian Rhythm Medicine Trio`, `Gene Targeting Medicine Trio`?**
  _High betweenness centrality (0.380) - this node is a cross-community bridge._
- **What connects `Argentina`, `Lithuania`, `Mexico` to the rest of the system?**
  _29 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Physics Laureates & Major Hubs` be split into smaller, more focused modules?**
  _Cohesion score 0.050239234449760764 - nodes in this community are weakly interconnected._
- **Why does `Sheet: ByCountry` connect `ByCountry Sheet & Single Nations` to `Physics Laureates & Major Hubs`, `Chemistry Laureates & Israel`, `US & Economic Sciences Laureates`, `Literature & European Laureates`, `Peace Prize Laureates & Orgs`, `United Kingdom Laureates`, `Japan & Chemistry/Physics Hubs`, `South Asia & South Africa`, `Workbook Structure & Wiki Sources`, `Belarus & Ukraine Peace Laureates`, `Australia Medicine Laureates`, `Norway Neuroscience & Literature`, `Liberia & Yemen Peace Laureates`, `Innate Immunity Medicine Laureates`, `DR Congo & Iraq Peace Laureates`, `Parasite Therapy Medicine Laureates`, `Touch & Temperature Medicine Trio`, `South Korea Laureates`, `Colombia Peace Laureate`, `Finland Peace Laureate`, `Kenya Peace Laureate`, `Venezuela Peace Laureate`, `Netherlands & OPCW`, `Tunisia National Dialogue Quartet`?**
  _High betweenness centrality (0.268) - this node is a cross-community bridge._
- **Should `Chemistry Laureates & Israel` be split into smaller, more focused modules?**
  _Cohesion score 0.06144393241167435 - nodes in this community are weakly interconnected._
- **Why does `Peace` connect `Peace Prize Laureates & Orgs` to `Tunisia National Dialogue Quartet`, `ByCountry Sheet & Single Nations`, `Japan & Chemistry/Physics Hubs`, `South Asia & South Africa`, `Workbook Structure & Wiki Sources`, `Belarus & Ukraine Peace Laureates`, `Liberia & Yemen Peace Laureates`, `DR Congo & Iraq Peace Laureates`, `South Korea Laureates`, `Colombia Peace Laureate`, `Finland Peace Laureate`, `Kenya Peace Laureate`, `Venezuela Peace Laureate`, `Netherlands & OPCW`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Should `US & Economic Sciences Laureates` be split into smaller, more focused modules?**
  _Cohesion score 0.08711433756805807 - nodes in this community are weakly interconnected._