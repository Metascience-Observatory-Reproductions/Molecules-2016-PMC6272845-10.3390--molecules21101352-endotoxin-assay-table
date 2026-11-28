"""Transcribe Table 3 of the article from the JATS XML (sources/<doi>.xml) into the repo CSV."""
import csv
import re
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
XML = HERE / "sources" / "10.3390--molecules21101352.xml"
OUT = HERE / "Molecules-2016-PMC6272845-10.3390--molecules21101352-endotoxin-assay-table.csv"

root = ET.parse(XML).getroot()
tw = [t for t in root.iter("table-wrap") if t.get("id") == "molecules-21-01352-t003"][0]
rows = tw.find("table").find("tbody").findall("tr")
samples = []
for tr in rows:
    tds = tr.findall("td")
    txt = ["".join(td.itertext()).strip() for td in tds]
    if len(tds) == 5:                      # first row of a sample: name, time 1, CV, recovery, contained
        samples.append({"Sample Name": txt[0], "t1": txt[1], "CV": txt[2], "Rec": txt[3], "Cont": txt[4]})
    elif len(tds) == 1:                    # second reaction time of the same sample
        samples[-1]["t2"] = txt[0]
    else:
        raise SystemExit(f"unexpected row {txt}")
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["row", "Sample Name", "Reaction Time (s) 1", "Reaction Time (s) 2",
                "Coefficient of Variation (%)", "Recovery (%)", "Contained (EU/mL)"])
    for i, s in enumerate(samples, 1):
        w.writerow([i, s["Sample Name"], s["t1"], s["t2"], s["CV"], s["Rec"], s["Cont"]])
print(len(samples), "rows written to", OUT.name)
