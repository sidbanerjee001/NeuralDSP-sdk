from neuraldsp_sdk import hello


def test_hello() -> None:
    assert hello() == "Hello from neuraldsp-sdk!"
