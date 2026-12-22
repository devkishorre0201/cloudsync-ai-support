from dotenv import load_dotenv
load_dotenv()
import argparse
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Annotated, TypedDict, Literal

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    SystemMessage
)
from langchain_core.documents import Document
from langchain_groq import ChatGroq
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages


SAMPLE_KB = [
    """CloudSync Pro subscription costs $19 per month.
    It includes 1TB storage, real-time sync across 5 devices,
    offline mode and 30-day version history.""",

    """CloudSync Basic is free and includes 5GB storage,
    sync across 2 devices and 7-day version history.""",

    """CloudSync Business costs $49 per month.
    It includes 5TB storage, sync across 20 devices,
    team collaboration and priority support.""",

    """Individual files up to 10GB are supported on Pro and Business.
    Basic users can upload files up to 2GB.""",

    """CloudSync uses AES-256 encryption at rest and in transit.
    It is SOC 2 Type II certified and follows a zero-knowledge architecture.""",

    """Refunds are available within 14 days of the charge.
    Customers can cancel from Account > Subscription > Cancel.""",

    """Customer support is available through the support portal.
    Billing disputes, fraud reports and serious technical issues
    can be escalated to a human support specialist."""
]


class SupportState(TypedDict):
    messages: Annotated[list, add_messages]
    user_input: str
    retrieved_context: str
    response: str
    escalate: bool
    ticket_id: str
    category: str
    priority: str


def create_ticket(user_input: str, category: str, priority: str) -> str:
    ticket_id = "CS-" + uuid.uuid4().hex[:8].upper()

    conn = sqlite3.connect("tickets.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id TEXT PRIMARY KEY,
            description TEXT,
            category TEXT,
            priority TEXT,
            status TEXT,
            created_at TEXT
        )
    """)

    cursor.execute("""
        INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?)
    """, (
        ticket_id,
        user_input,
        category,
        priority,
        "Open",
        datetime.now().isoformat()
    ))

    conn.commit()
    conn.close()

    return ticket_id


def retrieve_context(state: SupportState) -> SupportState:
    query = state["user_input"]

    if not hasattr(retrieve_context, "vectorstore"):
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        documents = [
            Document(page_content=text)
            for text in retrieve_context.kb_texts
        ]

        retrieve_context.vectorstore = FAISS.from_documents(
            documents,
            embeddings
        )

    docs = retrieve_context.vectorstore.similarity_search(query, k=3)

    context = "\n\n".join(
        doc.page_content for doc in docs
    )

    return {"retrieved_context": context}


def check_escalation(state: SupportState) -> SupportState:
    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0
    )

    prompt = [
        SystemMessage(content="""You are an intent classification system
for a customer support application.

ESCALATE when:
- The customer explicitly requests a human agent.
- The customer reports fraud, duplicate charges or payment disputes.
- The customer reports serious technical problems or data loss.
- The customer expresses a serious unresolved complaint.
- The customer requests cancellation requiring manual intervention.

DO NOT ESCALATE when:
- The customer asks general product questions.
- The customer asks about refund policies without reporting a problem.
- The customer requests ordinary troubleshooting.
- The customer asks about pricing, plans or product features.

Return exactly one word:
ESCALATE or ANSWER.

Do not provide explanations."""),
        HumanMessage(content=state["user_input"])
    ]

    try:
        result = llm.invoke(prompt).content.strip().upper()
        needs_escalation = result == "ESCALATE"
    except Exception:
        needs_escalation = True

    return {"escalate": needs_escalation}


def generate_response(state: SupportState) -> SupportState:
    llm = ChatGroq(
        model="openai/gpt-oss-20b",
        temperature=0.2
    )

    conversation = state["messages"][:-1]

    if state.get("escalate"):
        user_input = state["user_input"]

        classification_prompt = [
            SystemMessage(content="""You are an expert customer support ticket classifier.

Choose exactly one category:
Billing, Technical, Account, General.

Assign exactly one priority:

Critical:
- Confirmed or suspected account compromise.
- Serious security breach.
- Major data loss.
- Critical service outage affecting customer operations.

High:
- Duplicate charges or payment disputes.
- Fraud reports.
- Serious unresolved billing issues.
- Major technical problems.

Medium:
- Account access problems.
- Subscription cancellation requests.
- Issues requiring human support without immediate risk.

Low:
- Minor inconveniences.
- General assistance requests.
- Non-urgent account or product concerns.

Do not assign Critical merely because the customer is angry.

Return exactly this format:
Category: <category>
Priority: <priority>"""),
            HumanMessage(content=user_input)
        ]

        result = llm.invoke(classification_prompt).content

        category = "General"
        priority = "Medium"

        for line in result.splitlines():
            if line.lower().startswith("category:"):
                value = line.split(":", 1)[1].strip().title()

                if value in ["Billing", "Technical", "Account", "General"]:
                    category = value

            elif line.lower().startswith("priority:"):
                value = line.split(":", 1)[1].strip().title()

                if value in ["Critical", "High", "Medium", "Low"]:
                    priority = value

        ticket_id = create_ticket(
            user_input,
            category,
            priority
        )

        response_text = (
            "I understand your concern. I've created a support ticket for you.\n\n"
            f"**Ticket ID:** {ticket_id}\n\n"
            f"**Category:** {category}\n\n"
            f"**Priority:** {priority}\n\n"
            "**Status:** Open\n\n"
            "Your issue has been marked for human support."
        )

        return {
            "response": response_text,
            "messages": [AIMessage(content=response_text)],
            "ticket_id": ticket_id,
            "category": category,
            "priority": priority
        }

    messages = [
        SystemMessage(content=f"""You are a helpful customer support agent for CloudSync Pro.

Use this knowledge base context to answer accurately:

{state['retrieved_context']}

Be friendly, concise and solution-focused.
If unsure, say so honestly."""),
        *conversation,
        HumanMessage(content=state["user_input"])
    ]

    response = llm.invoke(messages)
    response_text = response.content

    return {
        "response": response_text,
        "messages": [AIMessage(content=response_text)]
    }


def build_graph():
    graph = StateGraph(SupportState)

    graph.add_node("retrieve", retrieve_context)
    graph.add_node("check_escalation", check_escalation)
    graph.add_node("generate", generate_response)

    graph.set_entry_point("retrieve")
    graph.add_edge("retrieve", "check_escalation")
    graph.add_edge("check_escalation", "generate")
    graph.add_edge("generate", END)

    return graph.compile()


def load_kb_texts(kb_dir: str | None) -> list[str]:
    if not kb_dir:
        return SAMPLE_KB

    root = Path(kb_dir)

    if not root.is_dir():
        raise ValueError(
            f"Knowledge base directory does not exist: {kb_dir}"
        )

    texts = []

    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".txt", ".md"}:
            texts.append(path.read_text(encoding="utf-8"))

    if not texts:
        raise ValueError(
            f"No .txt or .md files found in knowledge base directory: {kb_dir}"
        )

    return texts


def main():
    parser = argparse.ArgumentParser(
        description="Customer Support Agent"
    )

    parser.add_argument(
        "--kb-dir",
        help="Directory containing .txt or .md support knowledge base files"
    )

    args = parser.parse_args()

    retrieve_context.kb_texts = load_kb_texts(args.kb_dir)

    if hasattr(retrieve_context, "vectorstore"):
        delattr(retrieve_context, "vectorstore")

    agent = build_graph()

    state = {
        "messages": [],
        "user_input": "",
        "retrieved_context": "",
        "response": "",
        "escalate": False,
        "ticket_id": "",
        "category": "",
        "priority": ""
    }

    print("\nCustomer Support Agent (CloudSync Pro)")
    print("Type 'quit' to exit\n")

    while True:
        user_input = input("Customer: ").strip()

        if user_input.lower() in ("quit", "exit", "q"):
            break

        if not user_input:
            continue

        state["user_input"] = user_input
        state["messages"].append(
            HumanMessage(content=user_input)
        )

        state = agent.invoke(state)

        escalation_indicator = (
            " [ESCALATED]" if state.get("escalate") else ""
        )

        print(
            f"\nAgent{escalation_indicator}: {state['response']}\n"
        )


if __name__ == "__main__":
    main()
