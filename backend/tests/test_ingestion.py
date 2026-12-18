from fastapi.testclient import TestClient

from tests.conftest import get_demo_context


def test_csv_upload_validation_and_persistence(client: TestClient) -> None:
    token, apex_id = get_demo_context(client)
    headers = {"Authorization": f"Bearer {token}"}

    # Missing required headers returns 400 with structured details
    bad = client.post(
        f"/api/v1/businesses/{apex_id}/imports/transactions",
        headers=headers,
        files={"file": ("bad.csv", b"transaction_date,amount\n2026-12-01,100", "text/csv")},
    )
    assert bad.status_code == 400
    assert bad.json()["code"] == "CSV_VALIDATION_FAILED"

    # Mixed valid + invalid rows persists valid and flags invalid row
    csv_body = (
        "transaction_date,description,amount,direction,category,counterparty\n"
        "2026-12-28,Extra order payment,50000,IN,CUSTOMER_RECEIPT,New Buyer\n"
        "invalid-date,Bad row,-100,MAYBE,RAW_MATERIAL,Bad Supplier\n"
    ).encode("utf-8")

    ok = client.post(
        f"/api/v1/businesses/{apex_id}/imports/transactions",
        headers=headers,
        files={"file": ("dec_extra.csv", csv_body, "text/csv")},
    )
    assert ok.status_code == 200
    body = ok.json()
    assert body["validRows"] == 1
    assert body["errorRows"] >= 1

    # Duplicate file upload is skipped cleanly
    dup = client.post(
        f"/api/v1/businesses/{apex_id}/imports/transactions",
        headers=headers,
        files={"file": ("dec_extra.csv", csv_body, "text/csv")},
    )
    assert dup.status_code == 200
    assert dup.json()["status"] == "DUPLICATE_FILE_SKIPPED"
