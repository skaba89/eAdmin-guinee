from io import BytesIO
from zipfile import ZipFile

import pytest

from app.services.analytics_xlsx import request_counts_xlsx


def test_xlsx_contains_numeric_cells_and_literal_labels():
    content = request_counts_xlsx({"=1+1": 3, "a & b": 2}, 5)
    with ZipFile(BytesIO(content)) as archive:
        assert archive.testzip() is None
        sheet = archive.read("xl/worksheets/sheet1.xml")
        assert b'<c r="A2" t="inlineStr"><is><t>=1+1</t></is></c>' in sheet
        assert b'<c r="A3" t="inlineStr"><is><t>a &amp; b</t></is></c>' in sheet
        assert b'<c r="B4"><v>5</v></c>' in sheet
        assert b"<f>" not in sheet
        assert b"<f " not in sheet


def test_xlsx_rejects_bad_totals():
    with pytest.raises(ValueError):
        request_counts_xlsx({"soumise": 2}, 3)
    with pytest.raises(ValueError):
        request_counts_xlsx({"soumise": -1}, -1)
