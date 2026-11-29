from dataclasses import dataclass


@dataclass(frozen=True)
class Framework:
    name: str
    kind: str


KNOWN = {
    "fastapi": Framework("FastAPI", "serving"),
    "flask": Framework("Flask", "serving"),
    "streamlit": Framework("Streamlit", "serving"),
    "gradio": Framework("Gradio", "serving"),
    "torch": Framework("PyTorch", "ml"),
    "pytorch": Framework("PyTorch", "ml"),
    "tensorflow": Framework("TensorFlow", "ml"),
    "scikit-learn": Framework("scikit-learn", "ml"),
    "transformers": Framework("Hugging Face Transformers", "ml"),
    "mlflow": Framework("MLflow", "tracking"),
    "langchain": Framework("LangChain", "llm"),
    "openai": Framework("OpenAI SDK", "llm"),
}


def detect_frameworks(names: list[str]) -> list[Framework]:
    """Return known frameworks found in package names, without duplicates."""
    found = []
    seen = set()
    for name in names:
        framework = KNOWN.get(name)
        if framework is not None and framework.name not in seen:
            seen.add(framework.name)
            found.append(framework)
    return found
