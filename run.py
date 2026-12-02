"""Nigeria Labour Force Survey post-redesign observations; no imputation."""
from argparse import ArgumentParser
from csv import DictWriter
from hashlib import sha256
from html import escape
from pathlib import Path
import re,json,subprocess
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parent
URL="https://nigerianstat.gov.ng/pdfuploads/NLFS_Q2_2024.pdf"
SOURCE="https://microdata.nigerianstat.gov.ng/index.php/catalog/152/related-materials"
COLS={"youth_unemployment_pct":"Youth Unemployment Rate","overall_unemployment_pct":"Unemployment Rate","urban_unemployment_pct":"Urban Unemployment Rate","rural_unemployment_pct":"Rural Unemployment Rate","informal_employment_pct":"Informal Employment"}
NUM=r"\d+(?:\.\d+)?"
def parse(body):
    headings=re.search(r"Key Labour Market Indicators\s+((?:Q[1-4]\s+20\d{2}\s*){6})",body)
    if not headings: raise ValueError("Missing historical header")
    quarters=[f"{yr}-{q}" for q,yr in re.findall(r"(Q[1-4])\s+(20\d{2})",headings[1])]
    if quarters != ["2022-Q4","2023-Q1","2023-Q2","2023-Q3","2024-Q1","2024-Q2"]: raise ValueError("Unexpected published quarters")
    rows=[{"period":q} for q in quarters]
    for key,label in COLS.items():
        m=re.search(r"^"+re.escape(label)+r"[ \t]{2,}((?:"+NUM+r"[ \t]*){6})$",body,re.M)
        if not m: raise ValueError("Missing field: "+key)
        for row,v in zip(rows,m[1].split(),strict=True): row[key]=float(v)
    m=re.search(r"identified as NEET was ("+NUM+r")%, down\s+from ("+NUM+r")% in Q1 2024\..*?with ("+NUM+r")%\s+compared to ("+NUM+r")% for male",body,re.S)
    if not m: raise ValueError("Missing youth NEET estimates")
    current,previous,female,male=map(float,m.groups())
    for row in rows:
        row["youth_neet_pct"]={"2024-Q1":previous,"2024-Q2":current}.get(row["period"])
        row["youth_minus_overall_pp"]=round(row["youth_unemployment_pct"]-row["overall_unemployment_pct"],2)
    return rows,{"female_pct":female,"male_pct":male,"gap_pp":round(female-male,2)}
def dashboard(report):
    rows=report["rows"]; latest=rows[-1]; sex=report["youth_neet_by_sex_2024_q2"]
    body="".join("<tr>"+"".join("<td>"+escape(str(v) if v is not None else "—")+"</td>" for v in row.values())+"</tr>" for row in rows)
    headers="".join("<th>"+escape(k.replace("_"," "))+"</th>" for k in rows[0])
    bars="".join(f'<li><b>{r["period"]}</b> <meter min="0" max="10" value="{r["youth_unemployment_pct"]}">{r["youth_unemployment_pct"]}%</meter> {r["youth_unemployment_pct"]}%</li>' for r in rows)
    return f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Nigeria youth labour pulse</title>
<style>body{{font:16px system-ui;color:#183029;background:#eef5f1;margin:0}}main{{max-width:1000px;margin:auto;padding:20px}}h1{{font-size:2.2rem}}section{{background:white;border-radius:12px;padding:18px;margin:14px 0}}.wide{{overflow:auto}}td,th{{padding:9px;border-bottom:1px solid #cad9d2;text-align:left}}li{{list-style:none;padding:4px}}meter{{width:min(45vw,300px)}}</style>
<main><a href="../../index.html">Portfolio</a><h1>Nigeria youth labour pulse</h1><p>NBS Labour Force Survey · Historical post-redesign survey comparison; not the latest labour market assessment.</p>
<section><h2>Q2 2024: {latest["youth_unemployment_pct"]}% youth unemployment</h2><p>That was {latest["youth_minus_overall_pp"]:.1f} percentage points above the overall rate. Youth NEET was {latest["youth_neet_pct"]}%; female youth {sex["female_pct"]}%, male youth {sex["male_pct"]}% ({sex["gap_pp"]:.1f} percentage point gap).</p></section>
<section><h2>Youth unemployment by reported quarter</h2><ul>{bars}</ul><p>2023 Q4 is absent from the release's comparison table. Bars represent observed quarters; missing is not zero.</p></section>
<section class=wide><h2>Evidence table</h2><table><thead><tr>{headers}</tr></thead><tbody>{body}</tbody></table></section>
<section><h2>Interpretation</h2><p>Youth unemployment is a share of the youth labour force aged 15–24. NEET is a share of all youth aged 15–24. Urban, rural and informality figures here are all-age context, not youth breakdowns. No trend significance claim or comparison with pre-redesign estimates.</p><p><a href="{SOURCE}">NBS release catalogue</a> · <a href="observations.csv">Observed estimates</a> · <a href="report.json">Data provenance</a></p></section></main></html>"""
def main():
    p=ArgumentParser();p.add_argument("--pdf",type=Path,help="Optional local copy of the same NBS PDF");a=p.parse_args()
    if a.pdf: raw=a.pdf.read_bytes()
    else:
        with urlopen(URL,timeout=45) as f: raw=f.read()
    if not raw.startswith(b"%PDF-"): raise ValueError("Not a PDF")
    body=subprocess.run(["pdftotext","-layout","-","-"],input=raw,capture_output=True,check=True).stdout.decode()
    rows,sex=parse(body)
    report={"source":URL,"catalogue":SOURCE,"pdf_sha256":sha256(raw).hexdigest(),"source_sections":"Key Labour Market Indicators table and Youth NEET Estimate section","rows":rows,"youth_neet_by_sex_2024_q2":sex}
    (ROOT/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    (ROOT/"index.html").write_text(dashboard(report))
    with (ROOT/"observations.csv").open("w",newline="") as f:
        w=DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=="__main__": main()
