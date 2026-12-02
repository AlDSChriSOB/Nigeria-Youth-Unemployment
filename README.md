# NG19 · Nigeria youth labour pulse

Decision: which indicators should a skills programme monitor before deciding whether a change in youth labour-market conditions warrants follow-up? This historical case study distinguishes unemployment (among the 15–24 labour force) from NEET (among all 15–24-year-olds). It directly extracts public NBS Labour Force Survey statistics rather than using an ILO modelled series.

**Q2 2024:** youth unemployment 6.5%, overall unemployment 4.3%, youth NEET 12.5%. Female youth NEET 14.3%; male 10.9%, a 3.4 percentage-point gap. Youth unemployment fell from 8.4% in Q1 2024, but no statistical significance claim is made. 2023 Q4 is unavailable in the source table, not imputed. Informality and urban/rural unemployment are general labour-market context, not youth-specific. Do not join to pre-redesign NBS series; changes in survey concepts and methods invalidate simple comparisons.

Open `index.html` offline or use `observations.csv` and `report.json`. Rebuild with Python 3.10+ and Poppler's `pdftotext` on PATH: `python run.py` (or provide the original agency PDF with `--pdf`) then `python -m unittest -v`. The run records the original PDF hash and analytical sections. The underlying survey microdata are not copied or required. The reporting view is scoped to the source document, not a current national forecast.
