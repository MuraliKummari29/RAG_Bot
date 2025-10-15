#!/usr/bin/env python3
# batch_latest_pdfs.py

from __future__ import annotations

import argparse
import csv
import gc
import json
import os
import random
import re
import sys
import time
import multiprocessing
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# macOS WeasyPrint shared libs (no-op elsewhere)
if "DYLD_LIBRARY_PATH" not in os.environ:
    os.environ["DYLD_LIBRARY_PATH"] = "/opt/homebrew/lib"

# ------------------------------- Constants -------------------------------

TITLES = (12, 16, 17)
REQUESTS_TIMEOUT = 35
USER_AGENT = "Mozilla/5.0 (compatible; ecfr-batch-latest-pdfs/2.2; +https://example.org)"

VERSIONS_URL = "https://www.ecfr.gov/api/versioner/v1/versions/title-{title}.json?part={part}"
CHANGES_URL = "https://www.ecfr.gov/api/versioner/v1/changes/title-{title}/part-{part}.json"
TITLES_INFO_URL = "https://www.ecfr.gov/api/versioner/v1/titles.json"

# Point-in-time HTML (preferred), alternate, and current snapshot
RENDERER_HTML_URL = "https://www.ecfr.gov/api/renderer/v1/content/enhanced/{date}/title-{title}?part={part}"
RENDERER_HTML_URL_ALT = "https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-{title}/part-{part}?date={date}"
RENDERER_CURRENT_URL = "https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-{title}?part={part}"

# JSON structure & content for the exact snapshot
STRUCTURE_URL = "https://www.ecfr.gov/api/versioner/v1/structure/{date}/title-{title}.json?part={part}"
CONTENT_URL = "https://www.ecfr.gov/api/versioner/v1/content/{date}/title-{title}.json?part={part}"

HEADER_ALIASES = {"name", "filename", "document name"}

# ------------------------------ Caching ----------------------------------

# simple per-run GET cache (url -> parsed json) for JSON endpoints
_FETCH_CACHE: Dict[str, Optional[dict]] = {}

# ------------------------------- WeasyPrint ------------------------------

try:
    from weasyprint import HTML  # render from in-memory HTML
    HAVE_WEASY = True
except Exception:
    HAVE_WEASY = False

# ------------------------------ Networking ------------------------------

def session_with_retries(max_retries: int) -> requests.Session:
    s = requests.Session()
    retry = Retry(
        total=max_retries,
        backoff_factor=1.25,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET"]),
        raise_on_status=False,
        respect_retry_after_header=True,
    )
    adapter = HTTPAdapter(max_retries=retry, pool_connections=20, pool_maxsize=40)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    s.headers.update({"User-Agent": USER_AGENT, "Accept": "*/*"})
    return s

# --------------------------------- Utils --------------------------------

def ensure_dir(p: Path):
    p.mkdir(parents=True, exist_ok=True)

def require(cond: bool, msg: str):
    if not cond:
        raise ValueError(msg)

def parse_date(d: str) -> datetime:
    return datetime.strptime(d, "%Y-%m-%d")

def safe_filename_from_name(input_name: str, date: str) -> str:
    base = (input_name or "").strip()
    base = re.sub(r"\.(?i:pdf)$", "", base)
    base = re.sub(r"[\\/:*?\"<>|]", " ", base)
    base = re.sub(r"\s+", " ", base).strip() or "document"
    return f"{base}_{date}"

def read_names_from_csv(path: Path) -> List[str]:
    rows = []
    for enc in ("utf-8", "latin-1"):
        try:
            with open(path, "r", encoding=enc, newline="") as f:
                rows = list(csv.reader(f))
            break
        except Exception:
            rows = []
    require(rows, f"CSV empty/unreadable: {path}")
    header = [h.strip().lower() for h in rows[0]] if rows else []
    col_idx = next((i for i, h in enumerate(header) if h in HEADER_ALIASES), 0)
    vals: List[str] = []
    for row in rows[1:]:
        if not row:
            continue
        cell = row[col_idx].strip()
        if cell and not cell.startswith("#"):
            vals.append(cell)
    return vals

def extract_part_strict(s: str) -> Optional[int]:
    m = re.search(r"\b[Pp]art\s+(\d{1,5})\b", s)
    return int(m.group(1)) if m else None

def extract_part_relaxed(s: str) -> Optional[int]:
    m = re.search(r"\b(\d{1,3})\s*CFR\b.*?\b[Pp]art\s+(\d{1,5})\b", s)
    if m:
        return int(m.group(2))
    m2 = re.search(r"\b[Pp]art\s+(\d{1,5})\b", s)
    if m2:
        return int(m2.group(1))
    nums = re.findall(r"(\d{2,5})", s)
    return int(nums[-1]) if nums else None

def guess_title_from_text(s: str) -> Optional[int]:
    m = re.search(r"[Tt]itle\s+(\d{1,3})\b", s)
    if m:
        return int(m.group(1))
    m2 = re.search(r"\b(\d{1,3})\s*CFR\b", s)
    return int(m2.group(1)) if m2 else None

# ------------------------- eCFR Date/Title Discovery --------------------

def fetch_json(sess: requests.Session, url: str) -> Optional[dict]:
    cached = _FETCH_CACHE.get(url)
    if cached is not None:
        return cached
    r = sess.get(url, timeout=REQUESTS_TIMEOUT, headers={"Accept": "application/json"})
    if r.status_code != 200:
        _FETCH_CACHE[url] = None  # cache negative to avoid thrashing
        return None
    try:
        data = r.json()
        _FETCH_CACHE[url] = data
        return data
    except Exception:
        _FETCH_CACHE[url] = None
        return None

def latest_from_versions(sess: requests.Session, title: int, part: int) -> Optional[str]:
    payload = fetch_json(sess, VERSIONS_URL.format(title=title, part=part))
    if not payload:
        return None
    meta = payload.get("meta") or {}
    d = meta.get("latest_amendment_date")
    if not d:
        cvs = payload.get("content_versions") or []
        dates = [cv.get("amendment_date") for cv in cvs if isinstance(cv.get("amendment_date"), str)]
        d = max(dates) if dates else None
    if d:
        _ = parse_date(d)
    return d

def latest_from_changes(sess: requests.Session, title: int, part: int) -> Optional[str]:
    payload = fetch_json(sess, CHANGES_URL.format(title=title, part=part))
    if not payload:
        return None
    changes = payload.get("changes") or []
    ds = [ch.get("issue_date") for ch in changes if isinstance(ch.get("issue_date"), str)]
    d = max(ds) if ds else None
    if d:
        _ = parse_date(d)
    return d

def title_latest_issue(sess: requests.Session, title: int) -> Optional[str]:
    payload = fetch_json(sess, TITLES_INFO_URL) or {}
    for t in payload.get("titles", []):
        if str(t.get("number")) == str(title):
            return t.get("latest_issue_date") or t.get("up_to_date_as_of") or t.get("latest_amended_on")
    return None

def choose_title_and_date(sess: requests.Session, part: int, hinted_title: Optional[int]) -> Optional[Tuple[int, str]]:
    best: Optional[Tuple[int, str]] = None
    candidates = [hinted_title] if hinted_title else list(TITLES)

    for t in [c for c in candidates if c]:
        d = latest_from_versions(sess, t, part)
        if d and (best is None or d > best[1] or (d == best[1] and t < best[0])):
            best = (t, d)

    if best is None:
        for t in [c for c in ([hinted_title] if hinted_title else TITLES) if c]:
            d = latest_from_changes(sess, t, part)
            if d and (best is None or d > best[1] or (d == best[1] and t < best[0])):
                best = (t, d)

    if best is None:
        for t in [c for c in ([hinted_title] if hinted_title else TITLES) if c]:
            d = title_latest_issue(sess, t)
            if d and (best is None or d > best[1] or (d == best[1] and t < best[0])):
                best = (t, d)

    return best

# ----------------------------- HTML + PDF --------------------------------

def _ensure_html_doc(txt: str, title: int, part: int) -> str:
    if "<html" not in txt.lower():
        return f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{title} CFR Part {part}</title></head><body>{txt}</body></html>"
    return txt

def fetch_renderer_html(sess: requests.Session, title: int, part: int, date: str) -> Optional[str]:
    for url in (
        RENDERER_HTML_URL.format(title=title, part=part, date=date),
        RENDERER_HTML_URL_ALT.format(title=title, part=part, date=date),
    ):
        r = sess.get(url, timeout=REQUESTS_TIMEOUT, headers={"Accept": "text/html"})
        if r.status_code != 200:
            continue
        txt = r.text or ""
        if ("Request Access" in txt) and ("eCFR.gov" in txt):
            continue
        return _ensure_html_doc(txt, title, part)
    return None

def fetch_renderer_current(sess: requests.Session, title: int, part: int) -> Optional[str]:
    r = sess.get(RENDERER_CURRENT_URL.format(title=title, part=part), timeout=REQUESTS_TIMEOUT, headers={"Accept": "text/html"})
    if r.status_code != 200:
        return None
    txt = r.text or ""
    if ("Request Access" in txt) and ("eCFR.gov" in txt):
        return None
    return _ensure_html_doc(txt, title, part)

def inject_header_footer(html: str, header_text: Optional[str]) -> str:
    if not header_text:
        return html
    safe_header = (header_text or "").replace("'", "\\'")
    style = (
        "<style>"
        "@page {"
        "  size: A4;"
        "  margin: 1in 0.75in 1in 0.75in;"
        "  @top-left { content: '" + safe_header + "'; font-size: 9pt; font-weight: 500; color: #000; }"
        "  @bottom-center { content: counter(page) ' of ' counter(pages); font-size: 10pt; color: #444; }"
        "}"
        "</style>"
    )
    lower = html.lower()
    i = lower.find("</head>")
    if i != -1:
        return html[:i] + style + html[i:]
    return "<!DOCTYPE html><html><head>" + style + "</head><body>" + html + "</body></html>"

def render_pdf_worker(src_html: str, dst_pdf: str, result_queue):
    try:
        from weasyprint import HTML as _HTML
        _HTML(string=src_html).write_pdf(dst_pdf)
        result_queue.put(("ok", ""))
    except Exception as e:
        result_queue.put(("err", str(e)))

def html_to_pdf(html_content: str, pdf_path: Path, header_text: Optional[str]) -> Tuple[bool, Optional[str]]:
    if pdf_path.exists():
        return True, None
    if not HAVE_WEASY:
        return False, "WeasyPrint is not installed. pip install weasyprint"
    html_for_render = inject_header_footer(html_content, header_text)
    max_retries = 3
    for attempt in range(1, max_retries + 1):
        gc.collect()
        ctx = multiprocessing.get_context("spawn")
        q = ctx.Queue()
        p = ctx.Process(target=render_pdf_worker, args=(html_for_render, str(pdf_path), q))
        try:
            p.start()
            p.join(timeout=300)
            if p.is_alive():
                p.terminate()
                p.join(5)
                if attempt == max_retries:
                    return False, "PDF generation timed out"
                time.sleep(1.0)
                continue
            if not q.empty():
                status, payload = q.get()
                if status == "ok":
                    return True, None
                if attempt == max_retries:
                    return False, f"PDF generation failed: {payload}"
                time.sleep(1.0)
                continue
            if p.exitcode and p.exitcode != 0:
                if attempt == max_retries:
                    return False, f"Renderer crashed (exit {p.exitcode})"
                time.sleep(1.0)
                continue
            if attempt == max_retries:
                return False, "Unknown PDF generation failure"
            time.sleep(1.0)
        finally:
            try:
                if p.is_alive():
                    p.terminate()
            except Exception:
                pass
            gc.collect()
    return False, "unreachable"

# --------------------------- eCFR Metadata -------------------------------

def _first_str(*vals) -> Optional[str]:
    for v in vals:
        if isinstance(v, str) and v.strip():
            return v.strip()
    return None

def _safe_write_json(path: Path, data: dict):
    try:
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass

def harvest_ecfr_metadata(sess: requests.Session, *, title: int, part: int, date: str, outdir: Path) -> Dict[str, object]:
    meta: Dict[str, object] = {"source": "eCFR Versioner"}

    versions_url = VERSIONS_URL.format(title=title, part=part)
    versions = fetch_json(sess, versions_url) or {}
    vm = versions.get("meta", {}) if isinstance(versions, dict) else {}
    latest_amendment_date = vm.get("latest_amendment_date")
    up_to_date_as_of = _first_str(vm.get("up_to_date_as_of"), vm.get("last_updated"), vm.get("last_modified"))

    structure_url = STRUCTURE_URL.format(title=title, part=part, date=date)
    content_url = CONTENT_URL.format(title=title, part=part, date=date)
    structure = fetch_json(sess, structure_url) or {}
    content = fetch_json(sess, content_url) or {}

    raw_dir = outdir / "_ecfr_raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    _safe_write_json(raw_dir / f"title-{title}_part-{part}_{date}.versions.json", versions)
    _safe_write_json(raw_dir / f"title-{title}_part-{part}_{date}.structure.json", structure)
    _safe_write_json(raw_dir / f"title-{title}_part-{part}_{date}.content.json", content)

    part_heading = None
    chapter_heading = None
    subchapter_heading = None
    node_id = None

    try:
        def walk(nodes):
            nonlocal part_heading, chapter_heading, subchapter_heading, node_id
            if not isinstance(nodes, list):
                return
            for n in nodes:
                label = (n.get("label") or "").upper()
                heading = n.get("heading") or n.get("title")
                if "CHAPTER" in label and not chapter_heading:
                    chapter_heading = heading
                if "SUBCHAPTER" in label and not subchapter_heading:
                    subchapter_heading = heading
                if ("PART" in label) and (str(part) in label) and not part_heading:
                    part_heading = heading
                    node_id = n.get("identifier") or n.get("node_id") or n.get("id")
                ch = n.get("children")
                if ch:
                    walk(ch)
        walk((structure.get("structure") or {}).get("children", []))
    except Exception:
        pass

    authority_note = None
    source_note = None
    try:
        def find_notes(obj):
            nonlocal authority_note, source_note
            if isinstance(obj, dict):
                txt = obj.get("text") or obj.get("content") or ""
                if isinstance(txt, str):
                    ut = txt.upper()
                    if "AUTHORITY:" in ut and not authority_note:
                        authority_note = txt.strip()
                    if "SOURCE:" in ut and not source_note:
                        source_note = txt.strip()
                for v in obj.values():
                    find_notes(v)
            elif isinstance(obj, list):
                for v in obj:
                    find_notes(v)
        find_notes(content)
    except Exception:
        pass

    meta.update({
        "ecfr": {
            "title": title,
            "part": part,
            "snapshot_date": date,
            "latest_amendment_date": latest_amendment_date,
            "up_to_date_as_of": up_to_date_as_of,
            "chapter_heading": chapter_heading,
            "subchapter_heading": subchapter_heading,
            "part_heading": part_heading,
            "node_id": node_id,
            "authority_note": authority_note,
            "source_note": source_note,
            "versions_url": versions_url,
            "structure_url": structure_url,
            "content_url": content_url,
        }
    })
    return meta

def extract_agency_from_name(name: str) -> str:
    n = name or ""
    if "CFPB" in n: return "Consumer Financial Protection Bureau"
    if "FDIC" in n: return "Federal Deposit Insurance Corporation"
    if "OCC" in n: return "Office of the Comptroller of the Currency"
    if "FRB" in n or "Federal Reserve" in n: return "Federal Reserve Board"
    if "NCUA" in n: return "National Credit Union Administration"
    if "SEC" in n: return "Securities and Exchange Commission"
    if "CFTC" in n: return "Commodity Futures Trading Commission"
    if "FTC" in n: return "Federal Trade Commission"
    if "Treasury" in n: return "Department of the Treasury"
    if "HUD" in n: return "Department of Housing and Urban Development"
    return "Unknown Agency"

def chapter_info_for_title(title: int) -> tuple:
    mapping = {
        12: ("Chapter I", "BUREAU OF CONSUMER FINANCIAL PROTECTION"),
        16: ("Chapter II", "FEDERAL TRADE COMMISSION"),
        17: ("Chapter III", "FEDERAL DEPOSIT INSURANCE CORPORATION"),
    }
    return mapping.get(title, ("Chapter", "UNKNOWN AGENCY"))

def write_sidecar_metadata(out_pdf: Path, *, title: int, part: int, date: str, name: str, ecfr_meta: Optional[Dict[str, object]] = None):
    try:
        agency = extract_agency_from_name(name)
        # prefer official eCFR headings if present; fallback to static mapping
        em = (ecfr_meta or {}).get("ecfr", {})
        chapter_heading_official = em.get("chapter_heading")
        chapter_heading_fallback, chapter_title_fallback = chapter_info_for_title(title)
        chapter_heading = chapter_heading_official or chapter_heading_fallback
        chapter_title = chapter_title_fallback

        now = datetime.utcnow()
        doc_id = f"CFR-{title}-{part}-{date.replace('-', '')}"

        meta = {
            "id": doc_id,
            "document_id": doc_id,
            "document_name": name,
            "author_org": agency,
            "cfr_title": title,
            "cfr_part": part,
            "cfr_reference": f"{title} CFR Part {part}",
            "chapter_heading": chapter_heading,
            "chapter_title": chapter_title,
            "effective_date": date,
            "generated_at": now.isoformat() + "Z",
            "pdf_path": str(out_pdf.resolve()),
            "status": "pdf_created",
            "source": "eCFR Renderer",
            # convenience fields for typical search schemas
            "searchTitle": name,
            "title": name,
            "author": agency,
            "category": f"{title} CFR Part {part}",
            "dateIngested": now.strftime("%Y-%m-%d"),
            "dateIssued": date,
            "recordCreationDate": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "recordChangeDate": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "recordIdentifier": doc_id,
            "urlPdf": str(out_pdf.resolve()),
            "schema_version": "1.0",
        }

        if ecfr_meta:
            meta.update(ecfr_meta)
            meta["ecfr_latest_amendment_date"] = em.get("latest_amendment_date")
            meta["ecfr_up_to_date_as_of"] = em.get("up_to_date_as_of")
            meta["ecfr_part_heading"] = em.get("part_heading")
            meta["ecfr_chapter_heading"] = em.get("chapter_heading")
            meta["ecfr_subchapter_heading"] = em.get("subchapter_heading")
            meta["ecfr_node_id"] = em.get("node_id")

        out_pdf.with_suffix(".json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    except Exception:
        pass

# --------------------------- Summary tracking ----------------------------

@dataclass
class Result:
    input_name: str
    status: str
    title: str = ""
    part: str = ""
    latest_date: str = ""
    pdf_path: str = ""
    error: str = ""

def write_summary(results: List[Result], outdir: Path) -> Path:
    ensure_dir(outdir)
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    path = outdir / f"summary-{ts}.csv"
    fields = ["input_name", "status", "title", "part", "latest_date", "pdf_path", "error"]
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in results:
            w.writerow(asdict(r))
    return path

# --------------------------------- Main ----------------------------------

def main():
    ap = argparse.ArgumentParser(description="Batch: eCFR PDFs at latest amended date per Part (with eCFR metadata).")
    ap.add_argument("--infile", required=True, help="CSV with one column (header: name/filename/document name).")
    ap.add_argument("--outdir", default="./ecfr_out_pdfs", help="Output directory (default: ./ecfr_out_pdfs)")
    ap.add_argument("--pause", type=float, default=0.6, help="Pause seconds between items (default 0.6)")
    ap.add_argument("--jitter", type=float, default=1.2, help="Additional random seconds per item (default 1.2)")
    ap.add_argument("--max-retries", type=int, default=5, help="HTTP retry budget (default 5)")
    ap.add_argument("--write-metadata", action="store_true", help="Write JSON sidecar metadata (includes eCFR fields).")
    ap.add_argument("--use-current", action="store_true", help="Skip date discovery; render current content.")
    ap.add_argument("--strict", action="store_true", help="Require literal 'Part ####' in CSV values.")
    ap.add_argument("--verbose", action="store_true", help="Verbose logs.")
    ap.add_argument("--quiet", action="store_true", help="Suppress progress output.")
    args = ap.parse_args()

    outdir = Path(args.outdir)
    ensure_dir(outdir)
    sess = session_with_retries(args.max_retries)

    names = read_names_from_csv(Path(args.infile))
    require(names, "No rows found in CSV.")

    results: List[Result] = []
    total = len(names)
    if args.quiet:
        args.verbose = False

    for idx, name in enumerate(names, 1):
        if args.verbose:
            print(f"\n[{idx}/{total}] {name}")

        try:
            part = extract_part_strict(name)
            if part is None and not args.strict:
                part = extract_part_relaxed(name)
            if part is None:
                raise ValueError("missing_part_number_in_name")

            hinted_title = guess_title_from_text(name)

            if args.use_current:
                date = datetime.utcnow().strftime("%Y-%m-%d")
                title = hinted_title if hinted_title else TITLES[0]
                html_txt = fetch_renderer_current(sess, title, part)
                if not html_txt:
                    raise RuntimeError("no_current_html_found")
            else:
                chosen = choose_title_and_date(sess, part, hinted_title)
                if not chosen:
                    if args.verbose: print("[WARN] No date found; attempting current fallback")
                    date = datetime.utcnow().strftime("%Y-%m-%d")
                    title = hinted_title if hinted_title else TITLES[0]
                    html_txt = fetch_renderer_current(sess, title, part)
                    if not html_txt:
                        raise RuntimeError("no_changes_found_and_no_current_html")
                else:
                    title, date = chosen
                    html_txt = fetch_renderer_html(sess, title, part, date)
                    if not html_txt:
                        if args.verbose: print("[WARN] Snapshot renderer blocked; trying current")
                        html_txt = fetch_renderer_current(sess, title, part)
                        if not html_txt:
                            raise RuntimeError("renderer_blocked_or_no_html")

            # Filenames based on input name + date (space-preserving, safe)
            stem = safe_filename_from_name(name, date)
            pdf_path = outdir / f"{stem}.pdf"

            if pdf_path.exists():
                status = "skipped_pdf_exists"
            else:
                header_text = f"{title} CFR Part {part} — up to date as of {date}"
                ok, err = html_to_pdf(html_txt, pdf_path, header_text=header_text)
                if not ok:
                    raise RuntimeError(err or "weasyprint_failed")
                status = "pdf_created"

            # Optimized metadata: skip network if sidecar already matches this snapshot
            if args.write_metadata:
                sidecar = pdf_path.with_suffix(".json")
                skip_meta = False
                if sidecar.exists():
                    try:
                        existing = json.loads(sidecar.read_text(encoding="utf-8"))
                        em = (existing.get("ecfr") or {})
                        same_title = str(existing.get("cfr_title")) == str(title)
                        same_part = str(existing.get("cfr_part")) == str(part)
                        same_date = em.get("snapshot_date") == date
                        if same_title and same_part and same_date:
                            skip_meta = True
                            if args.verbose:
                                print("  [META] Sidecar up-to-date; skipping metadata harvest")
                    except Exception:
                        pass

                if not skip_meta:
                    ecfr_meta = harvest_ecfr_metadata(sess, title=title, part=part, date=date, outdir=outdir)
                    write_sidecar_metadata(pdf_path, title=title, part=part, date=date, name=name, ecfr_meta=ecfr_meta)

            results.append(Result(
                input_name=name, status=status, title=str(title), part=str(part),
                latest_date=date, pdf_path=str(pdf_path if pdf_path.exists() else "")
            ))

        except Exception as e:
            if args.verbose:
                print(f"[FAIL] {e}")
            results.append(Result(input_name=name, status="error", error=str(e)))

        # polite throttling + periodic GC
        time.sleep(max(0.0, args.pause) + (random.uniform(0, args.jitter) if args.jitter > 0 else 0.0))
        if idx % 10 == 0:
            gc.collect()
            if args.verbose:
                print(f"  [GC after {idx}]")

    summary = write_summary(results, outdir)

    if not args.quiet:
        ok = sum(1 for r in results if r.status in ("pdf_created", "skipped_pdf_exists"))
        err = sum(1 for r in results if r.status == "error")
        print("\n=== BATCH COMPLETE ===")
        print(f"  Total:   {len(results)}")
        print(f"  Success: {ok}")
        print(f"  Errors:  {err}")
        print(f"  Summary: {summary.resolve()}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        sys.stderr.write(f"[FATAL] {e}\n")
        sys.exit(1)
