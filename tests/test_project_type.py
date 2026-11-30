from aetherflow.frameworks import Framework
from aetherflow.project_type import detect_project_type

FASTAPI = Framework("FastAPI", "serving")
TORCH = Framework("PyTorch", "ml")
LANGCHAIN = Framework("LangChain", "llm")
MLFLOW = Framework("MLflow", "tracking")


def test_serving_wins_over_ml():
    assert detect_project_type([TORCH, FASTAPI]) == "serving"


def test_ml_only_is_script():
    assert detect_project_type([TORCH]) == "script"


def test_llm_only_is_script():
    assert detect_project_type([LANGCHAIN]) == "script"


def test_tracking_only_is_unknown():
    assert detect_project_type([MLFLOW]) == "unknown"


def test_empty_is_unknown():
    assert detect_project_type([]) == "unknown"
