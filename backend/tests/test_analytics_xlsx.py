from io import BytesIO
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pytest

from app.services.analytics_xlsx import request_counts_xlsx


def test_xlsx_contains_numeric_cells_and_literal_labels():
    content = request_counts_xlsx({"=1+1": 3, "a & b": 2}, 5)
    with ZipFile(BytesIO(content)) as archive:
        assert archive.testzip() is None
        root = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        assert root.find(".//s:c[@r='A2']/s:is/s:t", ns).text == "=1+1"
        assert root.find(".//s:c[@r='B4']/s:v", ns).text == "5"
        assert root.find(".//s:f", ns) is None


def test_xlsx_rejects_bad_totals():
    with pytest.raises(ValueError):
        request_counts_xlsx({"soumise": 2}, 3)
    with pytest.raises(ValueError):
        request_counts_xlsx({"soumise": -1}, -1)
