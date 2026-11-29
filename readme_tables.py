"""Print the HTML table of the README (published vs generated, first and last rows of each class) from compare.csv."""
import csv
rows = list(csv.DictReader(open("compare.csv", encoding="utf-8")))
pick = lambda c: [r for r in rows if r["class"] == c]
print('<table>\n<tr><th rowspan="2">class</th><th rowspan="2">point</th><th rowspan="2">draws (first, second)</th>'
      '<th colspan="2">First Dimension</th><th colspan="2">Second Dimension</th></tr>\n'
      '<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>')
for c in ("Class 1", "Class 2"):
    rs = pick(c)
    for r in rs[:3] + [None] + rs[-2:]:
        if r is None:
            print('<tr><td colspan="7">(rows between: see compare.csv)</td></tr>')
            continue
        f = lambda k: f"{float(r[k]):.4f}"
        print(f'<tr><td>{c}</td><td>{r["point"]}</td><td>{r["draw_first_dimension"]}, {r["draw_second_dimension"]}</td>'
              f'<td>{f("First Dimension_published")}</td><td>{f("First Dimension_generated")}</td>'
              f'<td>{f("Second Dimension_published")}</td><td>{f("Second Dimension_generated")}</td></tr>')
print('</table>')
