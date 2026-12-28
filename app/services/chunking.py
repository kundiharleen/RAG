import re
import pdfplumber


def load_chunks(path, size=1500):
    lines = []
    with pdfplumber.open(path) as pdf:
        for n, page in enumerate(pdf.pages, 1):
            for line in (page.extract_text() or "").splitlines():
                if not re.match(r"\s*(02024R1689|[▼►])", line):
                    lines.append((n, line))

    chunks, article, buf, start = [], "Front matter", "", 1

    def flush():
        if buf.strip():
            chunks.append({"text": f"{article}\n{buf.strip()}", "page_number": start})

    for n, line in lines:
        heading = re.fullmatch(r"\s*(Article \d+[a-z]?|ANNEX [IVXL]+)\s*", line)
        if heading or len(buf) + len(line) > size:
            flush()
            buf = ""
            if heading:
                article = heading[1]
        if not buf:
            start = n
        buf += line + "\n"
    flush()

    for c in chunks:
        c["text"] = c["text"].replace("\u00ad\n", "").replace("\u00ad", "")
    return chunks