# Instructions for the verifier (LLM-2)

You independently re-transcribe specific tables from published open-access articles, so that another model's
transcription can be checked. Work blind: do NOT open anything in /home/claude/ma/audit/raw/ or /home/claude/ma/audit/out/,
and do not open /home/claude/ma/evidence/. Read only the live article.

Packets: /home/claude/ma/audit/verify_packets.json. Each packet gives rec, doi, which tables to read ("read"),
optional table hints and the sample labels. For each packet: open https://doi.org/<doi> in your own Chrome tab
(tabs_context_mcp first, create a tab, close it at the end). Use get_page_text, table pages, or screenshots/zoom
for image tables and PDF viewers. Never sign in, enter credentials, solve CAPTCHAs or download files: record "blocked".

Write /home/claude/ma/audit/raw_v/rec<rec>.json using the same schema as described in
/home/claude/ma/audit/COLLECTOR_INSTRUCTIONS.md, but fill ONLY the parts listed in "read" (leave other keys null/empty).
Copy every number exactly as printed, as strings (keep decimals, signs, symbols like "<.001", stars; keep printed typos as printed).
In the measurement model, a construct entry is a construct (not an item); put item rows in "items".
If the table has columns you cannot place (e.g. item mean, SD, VIF), ignore them, and say so in notes.
Use the sample labels given in the packet, in the same order.
In "notes", describe anything that may make values ambiguous (merged cells, unlabelled columns, figure-only values),
and record verbatim any sentence claiming discriminant validity or significance that conflicts with the printed numbers.
After each rec append "<rec>\t<status>\t<note>" to /home/claude/ma/audit/verify_status.txt.
Exactness matters more than speed.
