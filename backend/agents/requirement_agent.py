from pydantic import BaseModel, Field

from llm import get_chat_model
from prompts.prompts import mentor_prompt
from rag.retriever import retrieve_context


class RequirementOutput(BaseModel):
    functional_requirements: str = Field(description="Bullet list of main product features")
    non_functional_requirements: str = Field(description="Bullet list of quality attributes")


def run_requirement_agent(state):
    context = retrieve_context(state["query"])
    llm = get_chat_model(temperature=0.2).with_structured_output(RequirementOutput)
    prompt = mentor_prompt(
        "Requirement Agent",
        "Extract functional and non-functional requirements for the requested system.",
        "Return only the structured fields requested by the schema.",
    )
    output = (prompt | llm).invoke({"query": state["query"], "context": context})
    text = (
        f"Functional Requirements:\n{output.functional_requirements}"
        f"\n\nNon Functional Requirements:\n{output.non_functional_requirements}"
    )
    return {"retrieved_context": context, "requirements": text}
