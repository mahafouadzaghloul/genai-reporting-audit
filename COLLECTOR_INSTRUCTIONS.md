# Instructions for the table collector (LLM-1)

You re-open published open-access articles in Chrome (Claude in Chrome tools) and transcribe, verbatim, the
statistics needed for a reporting-quality audit. You never sign in, never enter credentials, never solve CAPTCHAs,
never download files. If a page needs any of those, record status "blocked" and move on.

Work list: /home/claude/ma/audit/worklist.csv (columns rec, doi, Title, ...). Process only the recs you are assigned.
For each rec: open https://doi.org/<doi> in your own new tab (call tabs_context_mcp first, create a tab, close it when done).
Read with get_page_text; when tables are images or text extraction is truncated, open table pages (e.g. /tables/N) or
take screenshots / zoom (save_to_disk true) and transcribe from the image, copying the saved image to
/home/claude/ma/audit/img/rec<rec>_<label>.png.

Write /home/claude/ma/audit/raw/rec<rec>.json with exactly this structure (use null when not reported; never invent
or compute values; copy numbers exactly as printed, as strings, keeping printed decimals, signs and symbols like "<.001" or "***"):

{
 "rec": "...", "status": "ok" | "blocked" | "partial", "source": "url actually read + how (html/pdf viewer/table pages)",
 "samples": [ {
   "label": "S1",
   "n_statements": [ {"value": "...", "where": "abstract|method p.X|table X|df ...", "quote": "short verbatim"} ],
   "software": "verbatim or null", "method": "PLS-SEM|CB-SEM|regression|other (verbatim)",
   "cmb_assessed": true|false|null, "cmb_how": "verbatim short or null",
   "items_reported": true|false, 
   "constructs": [ {"name": "as printed", "abbr": "...", "items": [ {"code": "PE1", "wording": "verbatim or null", "loading": "0.812" } ],
                    "alpha": "...", "cr": "...", "rho_a": "...", "ave": "...", "where": "table X p.Y"} ],
   "fornell_larcker": {"where": "...", "labels": [...], "matrix": [[...]], "diag_is": "sqrtAVE|AVE|unclear", "claim": "verbatim sentence about whether criterion is met"},
   "htmt": {"where": "...", "labels": [...], "matrix": [[...]], "claim": "verbatim"},
   "correlations": {"where": "...", "labels": [...], "matrix": [[...]], "note": "lower triangle as printed; diagonal as printed"},
   "paths": [ {"path": "PE -> BI", "beta": "...", "se": "...", "t": "...", "p": "...", "ci": "...", "supported": "verbatim e.g. Supported", "where": "table X"} ],
   "r2": [ {"construct": "BI", "value": "..."} ]
 } ],
 "notes": "anything odd: inconsistencies you notice, unreadable cells, tables split across pages"
}

Matrices: transcribe every cell as printed; empty cells as "". Keep the printed row/column order.
If a paper has no structural model (e.g. regression), put coefficients in "paths" with what is printed (B/beta/t/p).
Transcribe ALL constructs and ALL paths, not only those used in the meta-analysis.
After each rec, append one line to /home/claude/ma/audit/collect_status.txt: "<rec>\t<status>\t<one-line note>".
Existing saved evidence for each rec is in /home/claude/ma/evidence/text/rec<rec>.txt and /home/claude/ma/evidence/rec<rec>_*;
you may use it to locate tables, but transcribe from the live article.
Be careful and exact: this dataset will be used to recompute CR, AVE and p-values, so a single mistyped digit creates a false finding.
