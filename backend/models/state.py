from typing import TypedDict


class DesignState(TypedDict, total=False):
    query: str
    retrieved_context: str
    requirements: str
    architecture: str
    database: str
    scaling: str
    final_report: str

