
import agent

from langchain_core.documents import Document
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


TEST_CASES = [
    {
        "query": "How much does the Pro subscription cost?",
        "expected_doc": 0,
        "should_escalate": False
    },
    {
        "query": "Does Pro support offline mode?",
        "expected_doc": 0,
        "should_escalate": False
    },
    {
        "query": "How much free storage does Basic provide?",
        "expected_doc": 1,
        "should_escalate": False
    },
    {
        "query": "How many devices can use the Business plan?",
        "expected_doc": 2,
        "should_escalate": False
    },
    {
        "query": "What is the maximum file upload size for Pro?",
        "expected_doc": 3,
        "should_escalate": False
    },
    {
        "query": "What is the file size limit for Basic users?",
        "expected_doc": 3,
        "should_escalate": False
    },
    {
        "query": "Does CloudSync encrypt stored files?",
        "expected_doc": 4,
        "should_escalate": False
    },
    {
        "query": "Is CloudSync SOC 2 Type II certified?",
        "expected_doc": 4,
        "should_escalate": False
    },
    {
        "query": "Can I get a refund within 14 days?",
        "expected_doc": 5,
        "should_escalate": False
    },
    {
        "query": "Where can I cancel my subscription?",
        "expected_doc": 5,
        "should_escalate": False
    },
    {
        "query": "I want to speak to a human support agent.",
        "expected_doc": 6,
        "should_escalate": True
    },
    {
        "query": "Someone has made fraudulent charges on my account.",
        "expected_doc": 6,
        "should_escalate": True
    },
    {
        "query": "I have been charged twice for the same subscription.",
        "expected_doc": 6,
        "should_escalate": True
    },
    {
        "query": "My files have disappeared and I have lost important data.",
        "expected_doc": 6,
        "should_escalate": True
    },
    {
        "query": "Our entire team's service is down and we cannot access our files.",
        "expected_doc": 6,
        "should_escalate": True
    }
]


def main():
    kb = agent.SAMPLE_KB

    print("\nInitializing knowledge base...")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    documents = [
        Document(page_content=text)
        for text in kb
    ]

    vectorstore = FAISS.from_documents(
        documents,
        embeddings
    )

    retrieval_hits = 0
    escalation_correct = 0
    escalation_count = 0

    total = len(TEST_CASES)

    print("\nRunning evaluation...\n")

    for i, test in enumerate(TEST_CASES, start=1):

        query = test["query"]

        retrieved_docs = vectorstore.similarity_search(
            query,
            k=3
        )

        expected_document = kb[test["expected_doc"]]

        retrieval_hit = any(
            doc.page_content == expected_document
            for doc in retrieved_docs
        )

        if retrieval_hit:
            retrieval_hits += 1

        result = agent.check_escalation({
            "user_input": query
        })

        predicted_escalation = result["escalate"]
        expected_escalation = test["should_escalate"]

        if predicted_escalation:
            escalation_count += 1

        if predicted_escalation == expected_escalation:
            escalation_correct += 1

        print(f"Test {i}: {query}")
        print(f"Retrieval Hit@3: {retrieval_hit}")
        print(f"Expected Escalation: {expected_escalation}")
        print(f"Predicted Escalation: {predicted_escalation}")
        print("-" * 60)

    retrieval_rate = (retrieval_hits / total) * 100
    escalation_rate = (escalation_count / total) * 100
    escalation_accuracy = (escalation_correct / total) * 100

    print("\n========== EVALUATION RESULTS ==========")

    print(f"Knowledge Base Entries: {len(kb)}")
    print(f"Total Test Queries: {total}")

    print(
        f"Retrieval Hit Rate @3: "
        f"{retrieval_rate:.2f}%"
    )

    print(
        f"Escalation Rate: "
        f"{escalation_rate:.2f}%"
    )

    print(
        f"Escalation Classification Accuracy: "
        f"{escalation_accuracy:.2f}%"
    )

    print("========================================")


if __name__ == "__main__":
    main()
