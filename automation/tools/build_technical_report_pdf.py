#!/usr/bin/env python3
"""
build_technical_report_pdf.py
Converts docs/report/TVI_Enterprise_Network_Technical_Report.md into an executive-grade,
vector-sharp PDF at docs/report/technical-report.pdf using pure Python Markdown->HTML
parsing + inline SVG embedding + headless Microsoft Edge print-to-PDF.
"""

import html
import re
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MD_PATH = REPO_ROOT / "docs" / "report" / "TVI_Enterprise_Network_Technical_Report.md"
PDF_PATH = REPO_ROOT / "docs" / "report" / "technical-report.pdf"
DESIGN_DIR = REPO_ROOT / "docs" / "02-network-design"

EDGE_BIN = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
if not EDGE_BIN.exists():
    EDGE_BIN = Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")


def slugify(text: str) -> str:
    s = text.lower()
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
    s = re.sub(r"\s+", "-", s.strip())
    return s


def inline_format(text: str) -> str:
    text = text.replace("$\\rightarrow$", "→").replace("$\\leftrightarrow$", "↔").replace("$\\times$", "×").replace("$\\le$", "≤")
    # Protect inline code spans first
    code_spans = []

    def save_code(m):
        code_spans.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"@@CODESPAN_{len(code_spans) - 1}@@"

    text = re.sub(r"`([^`]+)`", save_code, text)
    text = html.escape(text)
    # Links [label](url)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{m.group(2) if m.group(2).startswith("#") else "#"}">{m.group(1)}</a>',
        text,
    )
    # Bold & Italic
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)

    for idx, span in enumerate(code_spans):
        text = text.replace(f"@@CODESPAN_{idx}@@", span)
    return text


def md_to_html_body(md_text: str) -> str:
    lines = md_text.splitlines()
    out = []
    i = 0
    n = len(lines)
    meta_lines = []

    while i < n:
        ln = lines[i]

        # Image embed (inline SVG directly for infinite vector crispness!)
        img_m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", ln.strip())
        if img_m:
            alt, rel = img_m.group(1), img_m.group(2)
            svg_file = (MD_PATH.parent / rel).resolve()
            if svg_file.exists() and svg_file.suffix.lower() == ".svg":
                svg_raw = svg_file.read_text(encoding="utf-8")
                svg_raw = re.sub(r'\swidth="[^"]*"', "", svg_raw, count=1)
                svg_raw = re.sub(r'\sheight="[^"]*"', "", svg_raw, count=1)
                out.append(f'<figure class="diagram-figure"><div class="svg-wrap">{svg_raw}</div><figcaption>{html.escape(alt)}</figcaption></figure>')
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^---+\s*$", ln.strip()):
            out.append("<hr/>")
            i += 1
            continue

        # Headings
        h_m = re.match(r"^(#{1,4})\s+(.*)$", ln)
        if h_m:
            lvl = len(h_m.group(1))
            raw_title = h_m.group(2).strip()
            hid = slugify(raw_title)
            cls = ' class="doc-title"' if lvl == 1 else ""
            out.append(f"<h{lvl} id=\"{hid}\"{cls}>{inline_format(raw_title)}</h{lvl}>")
            i += 1
            continue

        # Metadata block near top (**Dự án:** ...)
        if i < 20 and ln.strip().startswith("**") and ":" in ln:
            while i < n and lines[i].strip():
                meta_lines.append(f"<div class='meta-row'>{inline_format(lines[i].strip())}</div>")
                i += 1
            out.append("<div class='meta-box'>" + "\n".join(meta_lines) + "</div>")
            continue

        # GitHub Alert / Blockquote
        if ln.lstrip().startswith(">"):
            bq = []
            while i < n and lines[i].lstrip().startswith(">"):
                bq.append(re.sub(r"^>\s?", "", lines[i].lstrip()))
                i += 1
            alert_type = "callout-info"
            if bq and re.match(r"^\[!(IMPORTANT|WARNING|CAUTION|NOTE|TIP)\]", bq[0]):
                tag = re.match(r"^\[!(\w+)\]", bq[0]).group(1)
                bq[0] = re.sub(r"^\[!\w+\]\s*", "", bq[0])
                if tag in ("IMPORTANT", "WARNING", "CAUTION"):
                    alert_type = "callout-important"
            body = " ".join(s.strip() for s in bq if s.strip())
            out.append(f"<div class='callout {alert_type}'>{inline_format(body)}</div>")
            continue

        # Markdown Table
        if "|" in ln and i + 1 < n and re.match(r"^\s*\|?[\s:-]+\|[\s|:-]*$", lines[i + 1]):
            headers = [c.strip() for c in ln.strip().strip("|").split("|")]
            i += 2
            rows = []
            while i < n and "|" in lines[i] and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            th_html = "".join(f"<th>{inline_format(h)}</th>" for h in headers)
            tr_html = []
            for r in rows:
                while len(r) < len(headers):
                    r.append("")
                tds = "".join(f"<td>{inline_format(c)}</td>" for c in r[: len(headers)])
                tr_html.append(f"<tr>{tds}</tr>")
            out.append(f"<table><thead><tr>{th_html}</tr></thead><tbody>{''.join(tr_html)}</tbody></table>")
            continue

        # Fenced code block
        if ln.strip().startswith("```"):
            i += 1
            code_lines = []
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            out.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # Ordered / Unordered lists (supports 1 nested level)
        if re.match(r"^(\s*)([-*]|\d+\.)\s+", ln):
            is_ol = bool(re.match(r"^\s*\d+\.\s+", ln))
            tag = "ol" if is_ol else "ul"
            items = []
            while i < n and (re.match(r"^(\s*)([-*]|\d+\.)\s+", lines[i]) or (lines[i].startswith("   ") and lines[i].strip())):
                cur = lines[i]
                m_top = re.match(r"^([-*]|\d+\.)\s+(.*)$", cur)
                m_sub = re.match(r"^\s{2,}([-*]|\d+\.)\s+(.*)$", cur)
                if m_top:
                    items.append([inline_format(m_top.group(2).strip()), []])
                elif m_sub and items:
                    items[-1][1].append(inline_format(m_sub.group(2).strip()))
                elif items and cur.strip():
                    items[-1][0] += "<br/>" + inline_format(cur.strip())
                i += 1
            li_html = []
            for main_txt, subs in items:
                sub_block = f"<ul>{''.join(f'<li>{s}</li>' for s in subs)}</ul>" if subs else ""
                li_html.append(f"<li>{main_txt}{sub_block}</li>")
            out.append(f"<{tag}>{''.join(li_html)}</{tag}>")
            continue

        if not ln.strip():
            i += 1
            continue

        # Normal paragraph
        para = []
        while i < n and lines[i].strip() and not re.match(r"^(#{1,4}\s+|---+|!\[|>\s*|```|([-*]|\d+\.)\s+|\|)", lines[i].strip()):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline_format(' '.join(para))}</p>")

    return "\n".join(out)


CSS = """
@page {
  size: A4 portrait;
  margin: 15mm 15mm 16mm 15mm;
  @bottom-left {
    content: "TechViet Innovations (TVI) — Báo Cáo Kỹ Thuật Hạ Tầng Mạng Doanh Nghiệp";
    font-family: 'Segoe UI', Calibri, Arial, sans-serif;
    font-size: 8.5pt;
    color: #64748b;
  }
  @bottom-right {
    content: "Trang " counter(page) " / " counter(pages);
    font-family: 'Segoe UI', Calibri, Arial, sans-serif;
    font-size: 8.5pt;
    font-weight: 600;
    color: #475569;
  }
}
* { box-sizing: border-box; }
body {
  font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Calibri, Arial, sans-serif;
  font-size: 9.8pt;
  line-height: 1.48;
  color: #1e293b;
  margin: 0;
  padding: 0;
  background: #ffffff;
}
h1.doc-title {
  font-size: 18.5pt;
  font-weight: 800;
  color: #0f172a;
  margin: 0 0 4px 0;
  letter-spacing: -0.2px;
  line-height: 1.22;
}
h1.doc-title + h1.doc-title {
  font-size: 15.5pt;
  color: #1e3a8a;
  margin-top: 2px;
}
h2 {
  font-size: 12.5pt;
  font-weight: 700;
  color: #1e3a8a;
  border-bottom: 2px solid #cbd5e1;
  padding-bottom: 4px;
  margin-top: 18px;
  margin-bottom: 8px;
  page-break-after: avoid;
}
h1.doc-title + h2 {
  font-size: 11pt;
  font-weight: 600;
  color: #475569;
  border-bottom: none;
  margin-top: 2px;
  margin-bottom: 12px;
}
h3 {
  font-size: 10.6pt;
  font-weight: 700;
  color: #0f172a;
  margin-top: 12px;
  margin-bottom: 5px;
  page-break-after: avoid;
}
p { margin: 5px 0 8px 0; text-align: justify; }
ul, ol { margin: 5px 0 9px 0; padding-left: 20px; }
li { margin-bottom: 4px; }
li ul { margin-top: 3px; margin-bottom: 3px; }
hr { border: none; border-top: 1px solid #e2e8f0; margin: 13px 0; }
a { color: #1d4ed8; text-decoration: none; }
code {
  font-family: Consolas, 'Cascadia Mono', 'Courier New', monospace;
  font-size: 8.8pt;
  background: #f1f5f9;
  color: #0f172a;
  padding: 1px 4px;
  border-radius: 3px;
  border: 1px solid #e2e8f0;
}
pre {
  background: #0f172a;
  color: #f8fafc;
  padding: 9px 12px;
  border-radius: 6px;
  overflow-x: auto;
  font-size: 8.5pt;
  line-height: 1.4;
  page-break-inside: avoid;
}
pre code { background: transparent; color: inherit; border: none; padding: 0; }
.meta-box {
  background: #f8fafc;
  border-left: 4px solid #1e3a8a;
  border-top: 1px solid #e2e8f0;
  border-right: 1px solid #e2e8f0;
  border-bottom: 1px solid #e2e8f0;
  border-radius: 5px;
  padding: 9px 13px;
  margin: 10px 0 12px 0;
  font-size: 9.4pt;
}
.meta-row { margin: 2px 0; }
.callout {
  padding: 9px 12px;
  border-radius: 6px;
  margin: 9px 0;
  font-size: 9.4pt;
  page-break-inside: avoid;
}
.callout-info { background: #eff6ff; border-left: 4px solid #2563eb; color: #1e3a8a; }
.callout-important { background: #fff7ed; border-left: 4px solid #ea580c; color: #7c2d12; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 8px 0 12px 0;
  font-size: 8.7pt;
}
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th {
  background: #1e3a8a;
  color: #ffffff;
  font-weight: 700;
  text-align: left;
  padding: 6px 7px;
  border: 1px solid #1e3a8a;
}
th code {
  background: rgba(255, 255, 255, 0.18);
  color: #ffffff;
  border-color: rgba(255, 255, 255, 0.3);
}
td {
  padding: 5px 7px;
  border: 1px solid #cbd5e1;
  vertical-align: top;
}
tbody tr:nth-child(even) { background: #f8fafc; }
.diagram-figure {
  margin: 10px 0 14px 0;
  padding: 8px;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  background: #ffffff;
  page-break-inside: avoid;
}
.svg-wrap svg {
  width: 100%;
  height: auto;
  display: block;
}
figcaption {
  text-align: center;
  font-size: 9pt;
  font-weight: 700;
  color: #334155;
  margin-top: 6px;
}
"""


def main():
    md_text = MD_PATH.read_text(encoding="utf-8")
    body_html = md_to_html_body(md_text)
    full_html = f"""<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8"/>
  <title>TVI Enterprise Network — Technical Explanation Report</title>
  <style>{CSS}</style>
</head>
<body>
  <div style="width:48px;height:4px;background:#1e3a8a;border-radius:2px;margin-bottom:8px;"></div>
  {body_html}
</body>
</html>"""

    tmp_html = MD_PATH.parent / "_tmp_report_build.html"
    tmp_html.write_text(full_html, encoding="utf-8")
    try:
        subprocess.run(
            [
                str(EDGE_BIN),
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                "--disable-extensions",
                "--no-pdf-header-footer",
                f"--print-to-pdf={PDF_PATH}",
                tmp_html.as_uri(),
            ],
            check=True,
            capture_output=True,
            timeout=90,
        )
        print(f"[OK] Built vector PDF report: {PDF_PATH} ({PDF_PATH.stat().st_size:,} bytes)")
    finally:
        tmp_html.unlink(missing_ok=True)


if __name__ == "__main__":
    main()

