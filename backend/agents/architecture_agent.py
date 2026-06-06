from pydantic import BaseModel, Field

from llm import get_chat_model
from prompts.prompts import mentor_prompt
from rag.retriever import retrieve_context


class ArchitectureOutput(BaseModel):
    high_level_architecture: str
    components: str = Field(description="Bullet list of components")
    service_flow: str = Field(description="Bullet list of service flow steps")
    mermaid_diagram: str = Field(description="A valid Mermaid flowchart")


def clean_mermaid(text: str):
    return text.replace("```mermaid", "").replace("```", "").strip()


def run_architecture_agent(state):
    context = retrieve_context(state["query"])
    llm = get_chat_model(temperature=0.2).with_structured_output(ArchitectureOutput)
    prompt = mentor_prompt(
        "Architecture Agent",
        "Design a simple high-level architecture, components, request flow, and Mermaid diagram.",
        "Return only the structured fields requested by the schema.",
    )
    output = (prompt | llm).invoke({"query": state["query"], "context": context})
    text = (
        f"High Level Architecture:\n{output.high_level_architecture}\n\n"
        f"Components:\n{output.components}"
        f"\n\nService Flow:\n{output.service_flow}"
        + f"\n\nMermaid Diagram:\n```mermaid\n{clean_mermaid(output.mermaid_diagram)}\n```"
    )
    return {"architecture": text}
