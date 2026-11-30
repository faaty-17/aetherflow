from aetherflow.frameworks import Framework


def detect_project_type(frameworks: list[Framework]) -> str:
    """Classify a project from its detected frameworks.

    - serving: a web or UI serving framework is present
    - script: ML or LLM libraries without a serving framework
    - unknown: nothing recognized
    """
    kinds = {framework.kind for framework in frameworks}
    if "serving" in kinds:
        return "serving"
    if kinds & {"ml", "llm"}:
        return "script"
    return "unknown"
