# Oré database: Quechua texts of the Rituale seu Manuale Peruanum (1607)

Source: Leiden Puquina Working Group. 2009. *Oré database* (version 1). Retrieved from
<https://rituale.gitlab.io> (texts page: <https://rituale.gitlab.io/texts.html>), downloaded 2026-12-20.

Terms (from the texts page): "All of these texts can be downloaded and freely used under the
condition that this website is mentioned as the source of information in case any data is published."

* `pdf/`: the 50 Quechua PDFs (`pdf/text-*-Quechua_Ore.pdf`), as downloaded.
* `txt/`: text extracted from those PDFs once, on 2026-12-20, with pypdf 6.19.0 (Python 3.9),
  outside rongolab (pypdf is not a rongolab dependency). The PDFs carry a broken /ToUnicode map
  (the space glyph decodes as a letter), so the maps were removed and the text decoded from the
  fonts' /Encoding /Differences glyph names. Script used:

```python
import sys
from pathlib import Path
import pypdf
from pypdf.generic import NameObject

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)
for pdf in sorted(src.glob("*.pdf")):
    reader = pypdf.PdfReader(str(pdf))
    pages = []
    for page in reader.pages:
        fonts = page.get("/Resources", {}).get("/Font", {})
        for ref in fonts.values():
            f = ref.get_object()
            if NameObject("/ToUnicode") in f and "/Differences" in str(f.get("/Encoding")):
                del f[NameObject("/ToUnicode")]
        pages.append(page.extract_text() or "")
    (dst / (pdf.stem + ".txt")).write_text("\n".join(pages), encoding="utf-8")
```

Each file holds the text twice (as printed, then cut into numbered chunks such as `RQ1.`);
`rongolab/corpus/genre.py` reads only the first copy.
