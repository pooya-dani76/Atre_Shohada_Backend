from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
import tempfile
from bs4 import BeautifulSoup
import re

SEARCH_PREFIXES = {
    "شهید",
    "حاج",
    "حاجی",
    "کربلایی",
    "سردار",
    "دکتر",
    "مهندس",
    "استاد",
    "سید",
    "سیده",
}


def get_temp_image(name='test.png'):
    image = Image.new('RGB', (100, 100), color='red')
    temp_file = tempfile.NamedTemporaryFile(suffix='.png')
    image.save(temp_file, format='PNG')
    temp_file.seek(0)
    return SimpleUploadedFile(name, temp_file.read(), content_type='image/png')


def make_rtl(html):
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup.find_all(["p", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "li", "td", "th"]):
        tag["dir"] = "rtl"

    return str(soup)



def normalize_martyr_search(query: str) -> str:
    if not query:
        return ""

    query = re.sub(r"\s+", " ", query.strip())

    while True:
        original = query

        for prefix in SEARCH_PREFIXES:
            pattern = rf"^{re.escape(prefix)}(?:\s+|[:：\-–—]\s*|$)"
            query = re.sub(pattern, "", query, count=1)

        query = query.strip()

        if query == original:
            break

    return query.split()