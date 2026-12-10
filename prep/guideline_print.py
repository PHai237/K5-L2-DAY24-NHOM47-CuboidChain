"""Render the guideline Markdown to a local A4 print page without remote assets."""
import argparse
import html
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]


def inline(text):
    text=html.escape(text)
    text=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',text)
    return re.sub(r'`([^`]+)`',r'<code>\1</code>',text)


def render(source,out):
    if not out.resolve().is_relative_to((ROOT/'local').resolve()):
        raise ValueError('Draft print page stays under local/')
    rows=[]
    in_table=False
    for line in source.read_text(encoding='utf-8').splitlines():
        if line.startswith('|'):
            if re.fullmatch(r'[| :\-]+',line):continue
            if not in_table:
                rows.append('<table><colgroup><col class="rule"><col class="criterion"><col class="error"></colgroup>')
                in_table=True
                tag='th'
            else:tag='td'
            rows.append('<tr>'+''.join(f'<{tag}>{inline(cell.strip())}</{tag}>' for cell in line.strip('|').split('|'))+'</tr>')
        else:
            if in_table:rows.append('</table>');in_table=False
            if line.startswith('# '):rows.append('<h1>'+inline(line[2:])+'</h1>')
            elif line.strip():rows.append('<p>'+inline(line)+'</p>')
    if in_table:rows.append('</table>')
    page='''<!doctype html><html lang="vi"><meta charset="utf-8"><title>Guideline v0 — bản nháp</title><style>@page{size:A4 portrait;margin:11mm}*{box-sizing:border-box}body{font:10pt/1.2 Arial,sans-serif;color:#111;max-width:188mm;margin:0 auto}h1{font-size:15pt;margin:0 0 7pt}p{margin:6pt 0}table{border-collapse:collapse;width:100%;table-layout:fixed;font-size:9.6pt}td,th{border:1px solid #777;padding:5pt;vertical-align:top;overflow-wrap:anywhere}th{background:#e9edf2;text-align:left}.rule{width:17%}.criterion{width:52%}.error{width:31%}tr{break-inside:avoid}code{font:9pt Arial,sans-serif}strong{font-weight:700}</style>'''+''.join(rows)+'</html>'
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x',encoding='utf-8') as handle:handle.write(page)
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=ROOT/'ket-qua/guideline_v0.md')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    print(render(args.source,args.out))


if __name__=='__main__':main()
