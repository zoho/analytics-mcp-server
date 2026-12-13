from pathlib import Path
from unittest.mock import Mock
from uuid import uuid4

import pytest

from src.config import Settings
from src.tools.data_tools import query_data
from src.utils.analytics import data


@pytest.mark.parametrize(
    "limit,csv_content,expected_rows,expects_pagination",
    [
        pytest.param(1, "Amount\n42\n", [["Amount"], ["42"]], True, id="single-row-cap"),
        pytest.param(
            3,
            "Amount\n42\n43\n44\n",
            [["Amount"], ["42"], ["43"], ["44"]],
            True,
            id="full-page",
        ),
        pytest.param(1, "Amount\n", [["Amount"]], False, id="header-only"),
        pytest.param(0, "Amount\n", [["Amount"]], False, id="zero-cap"),
        pytest.param(2, "Amount\n42\n", [["Amount"], ["42"]], False, id="below-cap"),
    ],
)
async def test_query_data(monkeypatch, limit, csv_content, expected_rows, expects_pagination):
    def export_bulk_data(job_id, file_path):
        Path(file_path).write_text(csv_content, encoding="ascii")

    bulk = Mock()
    bulk.initiate_bulk_export_using_sql.return_value = uuid4().hex
    bulk.get_export_job_details.return_value = {"jobCode": "1004"}
    bulk.export_bulk_data.side_effect = export_bulk_data
    analytics_client = Mock()
    analytics_client.get_bulk_instance.return_value = bulk
    monkeypatch.setattr(data, "get_analytics_client_instance", lambda: analytics_client)
    monkeypatch.setattr(Settings, "QUERY_DATA_RESULT_ROW_LIMITS", limit)

    result = await query_data.fn("workspace-id", "SELECT Amount FROM Sales", org_id="org-id")

    bulk.initiate_bulk_export_using_sql.assert_called_once_with(
        f"SELECT Amount FROM Sales LIMIT {limit}", "CSV"
    )
    prefix, _, rows = result.rpartition("\n\n")
    assert rows == str(expected_rows)
    if expects_pagination:
        assert prefix.startswith(f"Here are the top {limit} rows for the given query.")
        assert "adjust the OFFSET" in prefix
    else:
        assert result == str(expected_rows)
