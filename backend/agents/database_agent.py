from pydantic import BaseModel

from llm import get_chat_model
from prompts.prompts import mentor_prompt
from rag.retriever import retrieve_context


class DatabaseOutput(BaseModel):
    database_choice: str
    reasoning: str
    basic_schema: str


def run_database_agent(state):
    context = retrieve_context(state["query"])
    llm = get_chat_model(temperature=0.2).with_structured_output(DatabaseOutput)
    prompt = mentor_prompt(
        "Database Agent",
        "Choose databases and propose a basic schema. Keep it practical for interviews.",
        "Return only the structured fields requested by the schema.",
    )
    output = (prompt | llm).invoke({"query": state["query"], "context": context})
    text = (
        f"Database Choice:\n{output.database_choice}\n\n"
        f"Reasoning:\n{output.reasoning}\n\n"
        f"Basic Schema:\n{output.basic_schema}"
    )
    return {"database": text}
