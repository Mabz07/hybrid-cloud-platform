import json
from lambda_function import lambda_handler


def test_lambda_handler():
    res = lambda_handler({"ping": "bridgeops"}, None)
    assert res["statusCode"] == 200
    body = json.loads(res["body"])
    assert body["app"] == "BridgeOps Sample Lambda"
    assert body["received_event"] == {"ping": "bridgeops"}