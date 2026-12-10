"""Build nobel.xlsx from Wikipedia Nobel laureate pages.

Run with:
    uv run --with pandas --with lxml --with openpyxl --with requests build_nobel.py
"""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
import difflib
from pathlib import Path
import re
import unicodedata
from urllib.parse import unquote

from lxml import html as lxml_html
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
import pandas as pd
import requests

HEADERS = {
    "User-Agent": (
        "NobelExcelBuilder/1.0 "
        "(https://en.wikipedia.org/; educational data collection script)"
    )
}

URLS = {
    "by_country": "https://en.wikipedia.org/wiki/List_of_Nobel_laureates_by_country",
    "laureates": "https://en.wikipedia.org/wiki/List_of_Nobel_laureates",
}

CATEGORIES = [
    "Physics",
    "Chemistry",
    "Physiology or Medicine",
    "Literature",
    "Peace",
    "Economic Sciences",
]

# Explicit mappings from Wikipedia country labels to canonical English names in ../kg-a/countries.xlsx (Info sheet).
COUNTRY_ALIASES = {
    "Russia/ USSR": "Russia",
    "Russia and Soviet Union": "Russia",
    "Czechia": "Czech Republic",
    "East Timor": "Timor-Leste",
    "China, People's Republic of": "China",
    "China, Republic of": "Taiwan",
    "Congo, Democratic Republic": "Democratic Republic of the Congo",
    "Myanmar (Burma)": "Myanmar",
    "The Bahamas": "Bahamas",
    "Bahamas, The": "Bahamas",
    "The Gambia": "Gambia",
    "Gambia, The": "Gambia",
    "Republic of Ireland": "Ireland",
    "United States of America": "United States",
    "UK": "United Kingdom",
    "USA": "United States",
    "Côte d'Ivoire": "Ivory Coast",
    "Türkiye": "Turkey",
}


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


def clean_name(value: str) -> str:
    """Clean a laureate name by stripping footnotes, repeat-prize markers, and asterisks."""
    text = re.sub(r"\[[^\]]*\]", "", value)
    text = re.sub(r"\s*\(\d+\)\s*$", "", text)
    text = text.replace("\xa0", " ").replace("*", "")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def strip_accents(text: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)
    )


def extract_wiki_slug(href: str | None) -> str | None:
    """Extract normalized Wikipedia article title from an href, ignoring non-article links."""
    if not href:
        return None
    m = re.search(r"/wiki/([^#?]+)", href)
    if not m:
        return None
    slug = unquote(m.group(1)).replace("_", " ").strip()
    if any(
        slug.startswith(prefix)
        for prefix in ("File:", "Help:", "Category:", "Wikipedia:", "Template:")
    ):
        return None
    return slug


def load_reference_countries(xlsx_path: Path) -> set[str]:
    """Read canonical English country names from the Info sheet of ../kg-a/countries.xlsx."""
    wb = load_workbook(xlsx_path, data_only=True, read_only=True)
    try:
        ws = wb["Info"]
        rows = list(ws.iter_rows(values_only=True))
    finally:
        wb.close()

    if not rows:
        raise RuntimeError(f"Info sheet in {xlsx_path} is empty.")
    headers = [str(h).strip() if h is not None else "" for h in rows[0]]
    country_idx = headers.index("Country")
    countries: set[str] = set()
    for r in rows[1:]:
        if r and len(r) > country_idx and r[country_idx]:
            countries.add(str(r[country_idx]).strip())
    return countries


def normalize_country(raw: str, ref_countries: set[str]) -> str:
    """Map a Wikipedia country name to its canonical name in countries.xlsx Info sheet."""
    cleaned = clean_text(raw) or ""
    if cleaned in ref_countries:
        return cleaned
    mapped = COUNTRY_ALIASES.get(cleaned, cleaned)
    if mapped in ref_countries:
        return mapped
    # Case-insensitive fallback against reference countries
    lower_lookup = {c.lower(): c for c in ref_countries}
    if mapped.lower() in lower_lookup:
        return lower_lookup[mapped.lower()]
    return mapped


def normalize_category(raw: str) -> str | None:
    low = raw.lower()
    if "physics" in low:
        return "Physics"
    if "chemistry" in low:
        return "Chemistry"
    if "medicine" in low or "physiology" in low:
        return "Physiology or Medicine"
    if "literature" in low:
        return "Literature"
    if "peace" in low:
        return "Peace"
    if "econom" in low:
        return "Economic Sciences"
    return None


def parse_by_country_summary(
    page_html: str, ref_countries: set[str]
) -> pd.DataFrame:
    """Parse the Summary table from List_of_Nobel_laureates_by_country into (Country, Laureates)."""
    doc = lxml_html.fromstring(page_html)
    wikitables = doc.xpath('//table[contains(@class,"wikitable")]')
    if not wikitables:
        raise RuntimeError("Could not locate summary wikitable on List_of_Nobel_laureates_by_country.")

    summary_tbl = wikitables[0]
    rows: list[dict[str, object]] = []
    seen: set[str] = set()

    for tr in summary_tbl.xpath(".//tr")[1:]:
        cells = tr.xpath("./th|./td")
        if len(cells) < 2:
            continue
        raw_country = clean_text(cells[0].text_content())
        raw_count = clean_text(cells[1].text_content())
        if not raw_country or not raw_count:
            continue

        country = normalize_country(raw_country, ref_countries)
        if country in seen:
            continue
        seen.add(country)

        # Extract the laureate count (before optional parenthetical prize count like "426 (429)").
        # Keep non-single ranges like "1–6" verbatim without inventing a single number.
        m_int = re.match(r"^(\d+)(?:\s*\(\d+\))?$", raw_count)
        if m_int:
            count_val: int | str = int(m_int.group(1))
        else:
            count_val = raw_count

        rows.append({"Country": country, "Laureates": count_val})

    return pd.DataFrame(rows, columns=["Country", "Laureates"])


def parse_laureates_by_country_sections(
    page_html: str, ref_countries: set[str]
) -> dict[tuple[int, str], list[dict[str, object]]]:
    """Parse per-country H3 sections on List_of_Nobel_laureates_by_country indexed by (year, category)."""
    doc = lxml_html.fromstring(page_html)
    by_yc: dict[tuple[int, str], list[dict[str, object]]] = defaultdict(list)

    for h3 in doc.xpath("//h3"):
        country_raw = clean_text(h3.text_content())
        if not country_raw:
            continue
        country = normalize_country(country_raw, ref_countries)

        parent = h3.getparent()
        sib = (
            parent.getnext()
            if parent is not None and "mw-heading" in (parent.get("class") or "")
            else h3.getnext()
        )
        while sib is not None:
            cls = sib.get("class") or ""
            if sib.tag in ("h2", "h3") or "mw-heading" in cls:
                break
            for li in sib.xpath("./li | .//ol/li | .//ul/li"):
                raw = re.sub(r"\s+", " ", li.text_content()).strip()
                years = [int(y) for y in re.findall(r"\b(19\d{2}|20\d{2})\b", raw)]
                if not years:
                    continue
                cat = normalize_category(raw)
                if not cat:
                    continue
                before_comma = raw.split(",")[0].strip()
                name_text = clean_name(before_comma)
                slug = None
                for a in li.xpath(".//a[@href]"):
                    s = extract_wiki_slug(a.get("href"))
                    if s:
                        slug = s
                        break
                entry = {
                    "Country": country,
                    "Name": name_text,
                    "Slug": slug,
                }
                for y in years:
                    by_yc[(y, cat)].append(entry)
            sib = sib.getnext()

    return by_yc


def parse_all_laureates(page_html: str) -> list[dict[str, object]]:
    """Parse the full 1901-latest table on List_of_Nobel_laureates with rowspan/colspan expansion."""
    doc = lxml_html.fromstring(page_html)
    wikitables = doc.xpath('//table[contains(@class,"wikitable")]')
    if not wikitables:
        raise RuntimeError("Could not locate main wikitable on List_of_Nobel_laureates.")

    tbl = wikitables[0]
    trs = tbl.xpath(".//tr")

    # Expand rowspan/colspan into a regular grid of (element, carried_from_span)
    grid: list[list[tuple[object, bool]]] = []
    occupied: dict[tuple[int, int], object] = {}
    for r_idx, tr in enumerate(trs[1:]):
        cells = tr.xpath("./th|./td")
        row_elems: list[tuple[object, bool]] = []
        c_idx = 0
        for cell in cells:
            while (r_idx, c_idx) in occupied:
                row_elems.append((occupied[(r_idx, c_idx)], True))
                c_idx += 1
            rs = int(cell.get("rowspan") or 1)
            cs = int(cell.get("colspan") or 1)
            for dr in range(rs):
                for dc in range(cs):
                    if dr > 0 or dc > 0:
                        occupied[(r_idx + dr, c_idx + dc)] = cell
            row_elems.append((cell, False))
            c_idx += 1
        while (r_idx, c_idx) in occupied:
            row_elems.append((occupied[(r_idx, c_idx)], True))
            c_idx += 1
        grid.append(row_elems)

    entries: list[dict[str, object]] = []
    for row_elems in grid:
        if len(row_elems) < 7:
            continue
        year_txt = re.sub(r"\D", "", row_elems[0][0].text_content())
        if len(year_txt) != 4:
            continue
        year = int(year_txt)

        for cat_idx, cat in enumerate(CATEGORIES):
            td, carried = row_elems[cat_idx + 1]
            if carried:
                continue
            full_txt = re.sub(r"\s+", " ", td.text_content()).strip()
            low = full_txt.lower()
            if (
                not full_txt
                or full_txt in ("—", "-", "–")
                or "not awarded" in low
                or "cancelled" in low
                or "world war" in low
            ):
                continue

            link_map: dict[str, str] = {}
            for a in td.xpath(".//a[@href]"):
                slug = extract_wiki_slug(a.get("href"))
                if slug:
                    a_txt = clean_name(a.text_content())
                    if a_txt:
                        link_map[a_txt] = slug

            parts = [p.strip() for p in full_txt.split(";") if p.strip()]
            for part in parts:
                name = clean_name(part)
                if not name or name.lower() == "none":
                    continue
                slug = link_map.get(name)
                if not slug:
                    for k, v in link_map.items():
                        if k.lower() == name.lower() or k in name or name in k:
                            slug = v
                            break
                entries.append(
                    {
                        "Name": name,
                        "Year": year,
                        "Category": cat,
                        "Slug": slug,
                    }
                )

    return entries


def name_tokens(text: str) -> list[str]:
    clean = strip_accents(text.lower())
    clean = re.sub(r"[^a-z\s-]", " ", clean)
    return [tok for tok in re.split(r"[\s-]+", clean) if tok]


def names_match(
    name1: str, slug1: str | None, name2: str, slug2: str | None
) -> bool:
    """Match a laureate between List_of_Nobel_laureates and List_of_Nobel_laureates_by_country."""
    if slug1 and slug2 and slug1.lower() == slug2.lower():
        return True
    n1 = strip_accents(name1.lower())
    n2 = strip_accents(name2.lower())
    if n1 == n2:
        return True
    t1 = name_tokens(name1)
    t2 = name_tokens(name2)
    if not t1 or not t2:
        return False
    # Same surname plus matching given-name token or first initial (prevents spousal false matches like Mosers)
    if len(t1) >= 2 and len(t2) >= 2 and t1[-1] == t2[-1]:
        g1, g2 = t1[:-1], t2[:-1]
        if g1[0][0] == g2[0][0] or any(tok in g2 for tok in g1 if len(tok) > 1):
            return True
    if set(t1).issubset(set(t2)) or set(t2).issubset(set(t1)):
        return True
    if difflib.SequenceMatcher(None, n1, n2).ratio() >= 0.80:
        return True
    return False


def build_laureates_2000_plus(
    all_laureates: list[dict[str, object]],
    bc_by_yc: dict[tuple[int, str], list[dict[str, object]]],
) -> pd.DataFrame:
    """Build Laureates (Name, Year, Category, Country) from 2000 through latest year.

    Laureates associated with multiple countries get one row per country.
    Organizations without a single-country listing keep a blank Country cell.
    """
    rows: list[dict[str, object]] = []
    for item in all_laureates:
        year = int(item["Year"])
        if year < 2000:
            continue
        name = str(item["Name"])
        cat = str(item["Category"])
        slug = item["Slug"]

        cands = bc_by_yc.get((year, cat), [])
        matched_countries = sorted(
            {
                str(c["Country"])
                for c in cands
                if names_match(name, slug, str(c["Name"]), c["Slug"])
            }
        )

        if matched_countries:
            for country in matched_countries:
                rows.append(
                    {
                        "Name": name,
                        "Year": year,
                        "Category": cat,
                        "Country": country,
                    }
                )
        else:
            rows.append(
                {
                    "Name": name,
                    "Year": year,
                    "Category": cat,
                    "Country": None,
                }
            )

    cat_order = {c: idx for idx, c in enumerate(CATEGORIES)}
    rows.sort(
        key=lambda r: (
            int(r["Year"]),
            cat_order.get(str(r["Category"]), 99),
            str(r["Name"]),
            str(r["Country"] or ""),
        )
    )
    return pd.DataFrame(rows, columns=["Name", "Year", "Category", "Country"])


def build_by_category(all_laureates: list[dict[str, object]]) -> pd.DataFrame:
    """Aggregate total laureate awards across all years by category."""
    counts = Counter(str(item["Category"]) for item in all_laureates)
    rows = [{"Category": cat, "Count": int(counts.get(cat, 0))} for cat in CATEGORIES]
    rows.sort(key=lambda r: (-int(r["Count"]), str(r["Category"])))
    return pd.DataFrame(rows, columns=["Category", "Count"])


def write_table_sheet(
    wb: Workbook,
    sheet_name: str,
    table_name: str,
    df: pd.DataFrame,
    is_first: bool = False,
    notes: list[tuple[str, str]] | None = None,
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
            if val is None or (isinstance(val, float) and pd.isna(val)):
                cell_val = None
            else:
                cell_val = val
            cell = ws.cell(row=row_idx, column=col_idx, value=cell_val)

            col_name = headers[col_idx - 1]
            if col_name in ("Laureates", "Count") and isinstance(cell_val, int):
                cell.number_format = "#,##0"
            elif col_name == "Year" and isinstance(cell_val, int):
                cell.number_format = "0"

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

    # Optional methodology notes below the table (separated by a blank row so Excel keeps them outside the table)
    if notes:
        start_row = nrows + 3
        ws.cell(row=start_row, column=1, value="Methodology Notes").font = Font(bold=True)
        for offset, (topic, detail) in enumerate(notes, start=1):
            r = start_row + offset
            ws.cell(row=r, column=1, value=topic).font = Font(bold=True)
            ws.cell(row=r, column=2, value=detail)

    # Auto-fit column widths (based on table contents, with sensible caps)
    for col_idx in range(1, ncols + 1):
        col_letter = get_column_letter(col_idx)
        max_len = len(str(headers[col_idx - 1])) + 4
        for row_idx in range(2, nrows + 2):
            v = ws.cell(row=row_idx, column=col_idx).value
            if v is not None:
                max_len = max(max_len, len(str(v)) + 2)
        ws.column_dimensions[col_letter].width = min(max(max_len, 12), 75)


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    ref_xlsx = base_dir.parent / "kg-a" / "countries.xlsx"
    ref_countries = load_reference_countries(ref_xlsx)

    bc_html, bc_retrieved = fetch_html(URLS["by_country"])
    laur_html, laur_retrieved = fetch_html(URLS["laureates"])

    df_by_country = parse_by_country_summary(bc_html, ref_countries)
    bc_by_yc = parse_laureates_by_country_sections(bc_html, ref_countries)
    all_laureates = parse_all_laureates(laur_html)
    df_laureates = build_laureates_2000_plus(all_laureates, bc_by_yc)
    df_by_category = build_by_category(all_laureates)

    min_year = int(df_laureates["Year"].min())
    max_year = int(df_laureates["Year"].max())
    all_min_year = min(int(x["Year"]) for x in all_laureates)
    all_max_year = max(int(x["Year"]) for x in all_laureates)

    df_sources = pd.DataFrame(
        [
            {
                "Sheet": "ByCountry",
                "URL": URLS["by_country"],
                "Retrieved": bc_retrieved,
            },
            {
                "Sheet": "Laureates",
                "URL": URLS["laureates"],
                "Retrieved": laur_retrieved,
            },
            {
                "Sheet": "Laureates",
                "URL": URLS["by_country"],
                "Retrieved": bc_retrieved,
            },
            {
                "Sheet": "ByCategory",
                "URL": URLS["laureates"],
                "Retrieved": laur_retrieved,
            },
        ],
        columns=["Sheet", "URL", "Retrieved"],
    )

    source_notes = [
        (
            "Multi-country laureates",
            "When a laureate is associated with two or more countries on List_of_Nobel_laureates_by_country, "
            "one row per country is kept in Laureates (no laureates are dropped and no countries are arbitrarily chosen).",
        ),
        (
            "Organizations",
            "Peace Prize organizations without a single-country listing on List_of_Nobel_laureates_by_country "
            "are kept in Laureates with a blank Country cell.",
        ),
        (
            "Country name matching",
            "English country names are aligned to the Info sheet in ../kg-a/countries.xlsx "
            "(e.g., Czechia -> Czech Republic, East Timor -> Timor-Leste, Russia/ USSR & Russia and Soviet Union -> Russia, "
            "China, People's Republic of -> China, China, Republic of -> Taiwan, Congo, Democratic Republic -> Democratic Republic of the Congo, "
            "Myanmar (Burma) -> Myanmar). Non-Info historical/regional entries in ByCountry (Tibet, Yugoslavia) are kept verbatim.",
        ),
        (
            "ByCountry counts",
            "Uses the Nobel laureate count from the Wikipedia summary table (excluding parenthetical multi-prize counts for "
            "United States, United Kingdom, France, and Poland). Taiwan is kept as Wikipedia's reported range '1–6'.",
        ),
        (
            "ByCategory scope",
            f"Counts all Nobel laureate awards across {all_min_year}–{all_max_year} from List_of_Nobel_laureates "
            "(excluding cancelled/unawarded years). Laureates sheet covers "
            f"{min_year}–{max_year}.",
        ),
    ]

    wb = Workbook()
    write_table_sheet(wb, "ByCountry", "tblByCountry", df_by_country, is_first=True)
    write_table_sheet(wb, "Laureates", "tblLaureates", df_laureates)
    write_table_sheet(wb, "ByCategory", "tblByCategory", df_by_category)
    write_table_sheet(wb, "Sources", "tblSources", df_sources, notes=source_notes)

    out_path = base_dir / "nobel.xlsx"
    wb.save(out_path)

    print(f"Saved {out_path}")
    print("Row counts (excluding header):")
    print(f"  ByCountry  (tblByCountry):  {len(df_by_country)}")
    print(f"  Laureates  (tblLaureates):  {len(df_laureates)} ({min_year}-{max_year})")
    print(f"  ByCategory (tblByCategory): {len(df_by_category)} ({all_min_year}-{all_max_year})")
    print(f"  Sources    (tblSources):    {len(df_sources)}")

    # Confirm Israel and United States appear in ByCountry
    print("\nByCountry confirmation:")
    for target in ("Israel", "United States"):
        match = df_by_country[df_by_country["Country"] == target]
        if not match.empty:
            val = match.iloc[0]["Laureates"]
            print(f"  FOUND: {target} -> {val} laureates")
        else:
            print(f"  MISSING: {target}")


if __name__ == "__main__":
    main()
