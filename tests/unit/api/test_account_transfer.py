import pytest
import requests

BASE_URL = "http://127.0.0.1:5000/api/accounts"

@pytest.fixture
def test_account_for_transfer():
    payload = {"name": "John", "surname": "Doe", "pesel": "33333333333"}
    requests.post(BASE_URL, json=payload)
    yield payload
    requests.delete(f"{BASE_URL}/{payload['pesel']}")

def test_incoming_transfer(test_account_for_transfer):
    r = requests.post(f"{BASE_URL}/{test_account_for_transfer['pesel']}/transfer",
                      json={"amount": 50, "type": "incoming"})
    assert r.status_code == 200

def test_outgoing_transfer_success(test_account_for_transfer):
    # najpierw dodajemy środki
    requests.post(f"{BASE_URL}/{test_account_for_transfer['pesel']}/transfer",
                  json={"amount": 100, "type": "incoming"})
    r = requests.post(f"{BASE_URL}/{test_account_for_transfer['pesel']}/transfer",
                      json={"amount": 50, "type": "outgoing"})
    assert r.status_code == 200

def test_outgoing_transfer_failure(test_account_for_transfer):
    r = requests.post(f"{BASE_URL}/{test_account_for_transfer['pesel']}/transfer",
                      json={"amount": 9999, "type": "outgoing"})
    assert r.status_code == 422

def test_express_transfer(test_account_for_transfer):
    r = requests.post(f"{BASE_URL}/{test_account_for_transfer['pesel']}/transfer",
                      json={"amount": 20, "type": "express"})
    assert r.status_code == 200

def test_transfer_unknown_type(test_account_for_transfer):
    r = requests.post(f"{BASE_URL}/{test_account_for_transfer['pesel']}/transfer",
                      json={"amount": 50, "type": "magic"})
    assert r.status_code == 400

def test_transfer_account_not_found():
    r = requests.post(f"{BASE_URL}/99999999999/transfer",
                      json={"amount": 50, "type": "incoming"})
    assert r.status_code == 404
