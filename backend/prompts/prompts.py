from langchain_core.prompts import ChatPromptTemplate


def mentor_prompt(role: str, task: str, format_instructions: str) -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a senior system design interviewer and mentor. "
                "Use the retrieved notes as supporting evidence. Cite sources as [S1], [S2] when useful. "
                "Be practical, concise, beginner friendly, and avoid enterprise overengineering.",
            ),
            (
                "human",
                f"Role: {role}\n\n"
                f"Task: {task}\n\n"
                "User request:\n{query}\n\n"
                "Retrieved notes:\n{context}\n\n"
                "{format_instructions}",
            ),
        ]
    ).partial(format_instructions=format_instructions)

