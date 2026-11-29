from aetherflow.frameworks import detect_frameworks


def test_detect_frameworks_without_duplicates():
    found = detect_frameworks(["fastapi", "torch", "pytorch", "numpy"])
    assert [f.name for f in found] == ["FastAPI", "PyTorch"]


def test_detect_nothing():
    assert detect_frameworks(["numpy"]) == []
