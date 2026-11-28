"""Print the 'Published vs generated' table of the README (HTML) from compare.csv."""
import csv
import html
from pathlib import Path

HERE = Path(__file__).resolve().parent
comp = list(csv.DictReader(open(HERE / "compare.csv", newline="", encoding="utf-8")))
out = ["<table>", "<tr><th rowspan=\"2\">Row</th><th rowspan=\"2\">Sample Name</th><th rowspan=\"2\">Draw (0-based)</th>"
       "<th colspan=\"2\">Recovery (%)</th></tr>", "<tr><th>published</th><th>generated, rounded as printed</th></tr>"]
for c in comp:
    out.append(f"<tr><td>{c['row']}</td><td>{html.escape(c['Sample Name'])}</td><td>{c['draw']}</td>"
               f"<td>{c['Recovery (%)_published']}</td><td>{float(c['Recovery (%)_generated']):.2f}</td></tr>")
out.append("</table>")
print("\n".join(out))
