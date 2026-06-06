from pydantic import BaseModel

from llm import get_chat_model
from prompts.prompts import mentor_prompt
from rag.retriever import retrieve_context


class ScalingOutput(BaseModel):
    caching: str
    load_balancing: str
    scaling_strategies: str


def run_scaling_agent(state):
    context = retrieve_context(state["query"])
    llm = get_chat_model(temperature=0.2).with_structured_output(ScalingOutput)
    prompt = mentor_prompt(
        "Scaling Agent",
        "Recommend caching, load balancing, and scaling strategies.",
        "Return only the structured fields requested by the schema.",
    )
    output = (prompt | llm).invoke({"query": state["query"], "context": context})
    text = (
        f"Caching:\n{output.caching}"
        f"\n\nLoad Balancing:\n{output.load_balancing}"
        f"\n\nScaling Strategies:\n{output.scaling_strategies}"
    )
    return {"scaling": text}
