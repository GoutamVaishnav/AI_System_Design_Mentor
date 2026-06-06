from pydantic import BaseModel

from llm import get_chat_model
from prompts.prompts import mentor_prompt
from rag.retriever import retrieve_context


class SummaryOutput(BaseModel):
    final_report: str


def run_summary_agent(state):
    context = retrieve_context(state["query"])
    llm = get_chat_model(temperature=0.1).with_structured_output(SummaryOutput)
    prompt = mentor_prompt(
        "Summary Agent",
        "Combine the agent outputs into one polished system design report with citations.",
        "Return only the structured fields requested by the schema.",
    )
    combined = (
        f"{state['query']}\n\n"
        f"Requirements:\n{state.get('requirements', '')}\n\n"
        f"Architecture:\n{state.get('architecture', '')}\n\n"
        f"Database:\n{state.get('database', '')}\n\n"
        f"Scaling:\n{state.get('scaling', '')}"
    )
    output = (prompt | llm).invoke({"query": combined, "context": context})
    return {"final_report": output.final_report}
