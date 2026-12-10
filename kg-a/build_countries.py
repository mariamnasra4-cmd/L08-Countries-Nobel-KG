"""Build countries.xlsx from Wikipedia tables.

Run with:
    uv run --with pandas --with lxml --with openpyxl --with requests build_countries.py
"""

from __future__ import annotations

from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
import re

from lxml import html as lxml_html
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
import pandas as pd
import requests

HEADERS = {
    "User-Agent": (
        "CountriesExcelBuilder/1.0 "
        "(https://en.wikipedia.org/; educational data collection script)"
    )
}

URLS = {
    "population": "https://en.wikipedia.org/wiki/List_of_countries_and_dependencies_by_population",
    "area": "https://en.wikipedia.org/wiki/List_of_countries_and_dependencies_by_area",
    "continent": "https://en.wikipedia.org/wiki/List_of_sovereign_states_and_dependent_territories_by_continent",
    "capitals": "https://en.wikipedia.org/wiki/List_of_national_capitals",
}

# Trailing parentheticals that denote administering state or political status rather than part of the name.
ADMIN_PARENS = {
    "UK",
    "US",
    "France",
    "China",
    "Australia",
    "Denmark",
    "Netherlands",
    "New Zealand",
    "Norway",
    "Finland",
    "Chile",
    "Argentina",
    "disputed",
    "Unclaimed",
    "de facto",
}

# Canonical English country/territory name mappings so every sheet uses the exact same name.
COUNTRY_ALIASES = {
    "Bahamas, The": "Bahamas",
    "The Bahamas": "Bahamas",
    "Gambia, The": "Gambia",
    "The Gambia": "Gambia",
    "Congo": "Republic of the Congo",
    "Congo, Republic of the": "Republic of the Congo",
    "Congo, Democratic Republic of the": "Democratic Republic of the Congo",
    "Korea, North": "North Korea",
    "Korea, South": "South Korea",
    "East Timor": "Timor-Leste",
    "Ivory Coast (Côte d'Ivoire)": "Ivory Coast",
    "Falklands": "Falkland Islands",
    "Guernsey, Bailiwick of": "Guernsey",
    "United States Virgin Islands": "U.S. Virgin Islands",
    "Sahrawi Arab Democratic Republic": "Western Sahara",
    "Åland Islands": "Åland",
    "French Southern Territories": "French Southern and Antarctic Lands",
}

# Non-country aggregates, continents, Antarctic claims, and double-counted internal subdivisions in Area.
AREA_EXCLUDE = {
    "Earth",
    "Antarctica",
    "Adélie Land",
    "Argentine Antarctica",
    "Australian Antarctic Territory",
    "British Antarctic Territory",
    "Chilean Antarctic Territory",
    "Marie Byrd Land",
    "Peter I Island",
    "Queen Maud Land",
    "Ross Dependency",
    "Kingdom of Denmark",
    "France (metropolitan)",
    "Norway (mainland)",
    "England",
    "Scotland",
    "Wales",
    "Northern Ireland",
    "Easter Island",
}

# Priority keywords used to order multiple capitals cleanly (official / de jure first).
CAPITAL_PRIORITY_KEYWORDS = (
    "official",
    "de jure",
    "constitutional",
    "executive",
    "legislative",
    "judicial",
    "administrative",
    "royal",
    "declared",
    "de facto",
    "former",
)


def fetch_html(url: str) -> tuple[str, str]:
    """Download a Wikipedia page with a User-Agent header and return (html, utc_timestamp)."""
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    retrieved = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return resp.text, retrieved


def clean_text(value: object) -> str | None:
    """Strip Wikipedia footnotes and normalize whitespace; return None if blank."""
    if value is None or pd.isna(value):
        return None
    text = re.sub(r"\[[^\]]*\]", "", str(value))
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text or None


def normalize_country(raw: object) -> str | None:
    """Normalize a raw country/dependency label to a single canonical English name."""
    text = clean_text(raw)
    if not text:
        return None
    m = re.match(r"^(.*?)\s*\(([^()]+)\)$", text)
    if m and m.group(2).strip() in ADMIN_PARENS:
        text = m.group(1).strip()
    return COUNTRY_ALIASES.get(text, text)


def parse_population(page_html: str) -> pd.DataFrame:
    """Parse List_of_countries_and_dependencies_by_population into (Country, Population, Date)."""
    tables = pd.read_html(StringIO(page_html))
    df = tables[0]
    rows: list[dict[str, object]] = []
    seen: set[str] = set()

    for _, r in df.iterrows():
        country = normalize_country(r.get("Location"))
        if not country or country == "World" or country in seen:
            continue
        seen.add(country)

        raw_pop = r.get("Population")
        pop_val: int | None = None
        if raw_pop is not None and not pd.isna(raw_pop):
            pop_str = clean_text(raw_pop)
            if pop_str:
                m = re.match(r"^([\d,]+(?:\.\d+)?)$", pop_str)
                if m:
                    pop_val = int(round(float(m.group(1).replace(",", ""))))

        date_val = clean_text(r.get("Date"))
        rows.append({"Country": country, "Population": pop_val, "Date": date_val})

    return pd.DataFrame(rows, columns=["Country", "Population", "Date"])


def parse_area(page_html: str) -> pd.DataFrame:
    """Parse List_of_countries_and_dependencies_by_area into (Country, Area_km2)."""
    tables = pd.read_html(StringIO(page_html))
    area_table = None
    for t in tables:
        cols = [str(c) for c in t.columns]
        if any("Country" in c for c in cols) and any("Total" in c for c in cols):
            area_table = t
            break
    if area_table is None:
        raise RuntimeError("Could not locate main Area table on Wikipedia page.")

    country_col = next(c for c in area_table.columns if "Country" in str(c))
    total_col = next(c for c in area_table.columns if "Total" in str(c))

    rows: list[dict[str, object]] = []
    seen: set[str] = set()

    for _, r in area_table.iterrows():
        country = normalize_country(r.get(country_col))
        if not country or country in AREA_EXCLUDE or country in seen:
            continue
        seen.add(country)

        total_str = clean_text(r.get(total_col))
        area_val: int | float | None = None
        if total_str:
            m = re.match(r"^([\d,]+(?:\.\d+)?)", total_str)
            if m:
                num_str = m.group(1).replace(",", "")
                num = float(num_str)
                area_val = int(num) if "." not in num_str else num

        rows.append({"Country": country, "Area_km2": area_val})

    return pd.DataFrame(rows, columns=["Country", "Area_km2"])


def parse_continents(page_html: str) -> dict[str, list[str]]:
    """Parse List_of_sovereign_states_and_dependent_territories_by_continent."""
    doc = lxml_html.fromstring(page_html)
    valid_continents = {
        "Africa",
        "Asia",
        "Europe",
        "North America",
        "Oceania",
        "South America",
    }
    continent_map: dict[str, list[str]] = {}
    current_h2: str | None = None

    for el in doc.xpath('//h2 | //table[contains(@class,"wikitable")]'):
        if el.tag == "h2":
            current_h2 = clean_text(el.text_content())
            continue
        if current_h2 not in valid_continents:
            continue

        for tr in el.xpath(".//tr")[1:]:
            tds = tr.xpath("./td")
            if not tds:
                continue
            raw = clean_text(tds[0].text_content())
            if not raw or raw.startswith(("↓", "↑")) or "→" in raw:
                continue
            # Common name precedes the en-dash/em-dash before the formal name.
            common = re.split(r"\s+[–—-]\s+", raw, maxsplit=1)[0].strip()
            country = normalize_country(common)
            if not country:
                continue
            conts = continent_map.setdefault(country, [])
            if current_h2 not in conts:
                conts.append(current_h2)

    return continent_map


def clean_capital_entry(raw_city: str) -> tuple[int, str | None]:
    """Strip parenthetical status notes from a capital city name and return (priority, city)."""
    text = clean_text(raw_city)
    if not text or text.lower() == "none":
        return (99, None)

    lower_text = text.lower()
    priority = len(CAPITAL_PRIORITY_KEYWORDS)
    for idx, kw in enumerate(CAPITAL_PRIORITY_KEYWORDS):
        if kw in lower_text:
            priority = idx
            break

    # Remove trailing parenthetical status annotations like "(official)", "(de facto)", etc.
    city = re.sub(r"\s*\([^()]*\)\s*$", "", text).strip()
    return (priority, city or None)


def parse_capitals(page_html: str) -> tuple[dict[str, str], dict[str, str]]:
    """Parse List_of_national_capitals into (capital_by_country, continent_by_country)."""
    tables = pd.read_html(StringIO(page_html))
    cap_table = None
    for t in tables:
        cols = [str(c) for c in t.columns]
        if any("City" in c for c in cols) and any("Country" in c for c in cols):
            cap_table = t
            break
    if cap_table is None:
        raise RuntimeError("Could not locate main Capitals table on Wikipedia page.")

    city_col = next(c for c in cap_table.columns if "City" in str(c))
    country_col = next(c for c in cap_table.columns if "Country" in str(c))
    cont_col = next(c for c in cap_table.columns if "Continent" in str(c))

    raw_cities: dict[str, list[tuple[int, str]]] = {}
    cap_continent: dict[str, str] = {}

    for _, r in cap_table.iterrows():
        country = normalize_country(r.get(country_col))
        if not country:
            continue

        # Map composite territory entries to their canonical names used across sheets.
        if country == "Saint Helena":
            country = "Saint Helena, Ascension and Tristan da Cunha"
        elif country == "Svalbard and Jan Mayen":
            country = "Svalbard"
        elif country in {"European Union", "Ascension Island", "Tristan da Cunha"}:
            continue

        cont = clean_text(r.get(cont_col))
        if cont and country not in cap_continent:
            cap_continent[country] = cont

        prio, city = clean_capital_entry(str(r.get(city_col)))
        if city:
            existing = [c for _, c in raw_cities.get(country, [])]
            if city not in existing:
                raw_cities.setdefault(country, []).append((prio, city))

    capitals: dict[str, str] = {}
    for country, entries in raw_cities.items():
        ordered = [city for _, city in sorted(entries, key=lambda x: x[0])]
        capitals[country] = "; ".join(ordered)

    return capitals, cap_continent


def build_info(
    continent_map: dict[str, list[str]],
    capitals: dict[str, str],
    cap_continent: dict[str, str],
) -> pd.DataFrame:
    """Combine continent and capital mappings into (Country, Continent, Capital)."""
    rows: list[dict[str, object]] = []
    for country in sorted(continent_map.keys()):
        conts = continent_map[country]
        if len(conts) == 1:
            continent = conts[0]
        else:
            # For transcontinental entries, use primary continent from Wikipedia if available.
            continent = cap_continent.get(country, "/".join(conts))

        capital = capitals.get(country)  # None -> blank cell in Excel
        rows.append({"Country": country, "Continent": continent, "Capital": capital})

    return pd.DataFrame(rows, columns=["Country", "Continent", "Capital"])


def write_table_sheet(
    wb: Workbook,
    sheet_name: str,
    table_name: str,
    df: pd.DataFrame,
    is_first: bool = False,
) -> None:
    """Write a DataFrame to an openpyxl worksheet formatted as a named Excel Table."""
    ws = wb.active if is_first else wb.create_sheet(title=sheet_name)
    ws.title = sheet_name

    headers = list(df.columns)
    ws.append(headers)

    header_font = Font(bold=True, color="FFFFFF")
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = header_font
        cell.alignment = Alignment(horizontal="left", vertical="center")

    for row_idx, row in enumerate(df.itertuples(index=False, name=None), start=2):
        for col_idx, val in enumerate(row, start=1):
            # Convert pandas NA/NaN to None so Excel leaves missing cells genuinely blank.
            if val is None or (isinstance(val, float) and pd.isna(val)):
                cell_val = None
            else:
                cell_val = val
            cell = ws.cell(row=row_idx, column=col_idx, value=cell_val)

            col_name = headers[col_idx - 1]
            if col_name == "Population" and isinstance(cell_val, int):
                cell.number_format = "#,##0"
            elif col_name == "Area_km2" and isinstance(cell_val, (int, float)):
                if isinstance(cell_val, int) or float(cell_val).is_integer():
                    cell.value = int(cell_val)
                    cell.number_format = "#,##0"
                else:
                    cell.number_format = "#,##0.##"

    nrows = len(df)
    ncols = len(headers)
    end_col = get_column_letter(ncols)
    table_ref = f"A1:{end_col}{nrows + 1}"

    tbl = Table(displayName=table_name, ref=table_ref)
    tbl.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium9",
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False,
    )
    ws.add_table(tbl)
    ws.freeze_panes = "A2"

    # Auto-fit column widths with room for filter dropdown arrows.
    for col_idx in range(1, ncols + 1):
        col_letter = get_column_letter(col_idx)
        max_len = len(str(headers[col_idx - 1])) + 4
        for row_idx in range(2, nrows + 2):
            v = ws.cell(row=row_idx, column=col_idx).value
            if v is not None:
                max_len = max(max_len, len(str(v)) + 2)
        ws.column_dimensions[col_letter].width = min(max(max_len, 12), 70)


def main() -> None:
    pop_html, pop_retrieved = fetch_html(URLS["population"])
    area_html, area_retrieved = fetch_html(URLS["area"])
    cont_html, cont_retrieved = fetch_html(URLS["continent"])
    cap_html, cap_retrieved = fetch_html(URLS["capitals"])

    df_pop = parse_population(pop_html)
    df_area = parse_area(area_html)
    continent_map = parse_continents(cont_html)
    capitals, cap_continent = parse_capitals(cap_html)
    df_info = build_info(continent_map, capitals, cap_continent)

    df_sources = pd.DataFrame(
        [
            {"Sheet": "Population", "URL": URLS["population"], "Retrieved": pop_retrieved},
            {"Sheet": "Area", "URL": URLS["area"], "Retrieved": area_retrieved},
            {"Sheet": "Info", "URL": URLS["continent"], "Retrieved": cont_retrieved},
            {"Sheet": "Info", "URL": URLS["capitals"], "Retrieved": cap_retrieved},
        ],
        columns=["Sheet", "URL", "Retrieved"],
    )

    wb = Workbook()
    write_table_sheet(wb, "Population", "tblPopulation", df_pop, is_first=True)
    write_table_sheet(wb, "Area", "tblArea", df_area)
    write_table_sheet(wb, "Info", "tblInfo", df_info)
    write_table_sheet(wb, "Sources", "tblSources", df_sources)

    out_path = Path(__file__).resolve().parent / "countries.xlsx"
    wb.save(out_path)

    print(f"Saved {out_path}")
    print("Row counts (excluding header):")
    print(f"  Population (tblPopulation): {len(df_pop)}")
    print(f"  Area       (tblArea):       {len(df_area)}")
    print(f"  Info       (tblInfo):       {len(df_info)}")
    print(f"  Sources    (tblSources):    {len(df_sources)}")


if __name__ == "__main__":
    main()
