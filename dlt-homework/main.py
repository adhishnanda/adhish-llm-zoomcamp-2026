from dotenv import load_dotenv

load_dotenv()

import logfire

from agent import faq_agent, SearchDeps
from ingest import build_index, load_faq_data


def main():

    # Configure Logfire using LOGFIRE_TOKEN from .env.
    logfire.configure(
        metrics=logfire.MetricsOptions(collect_in_spans=True)
    )

    # Automatically instrument Pydantic AI agent, model, and tool calls.
    logfire.instrument_pydantic_ai()

    # Download the FAQ and build the search index
    documents = load_faq_data()
    index = build_index(documents)

    # Inject the index into the agent via the dependency container
    deps = SearchDeps(index=index)

    # Ask a question. run_sync blocks until the agent is done;
    # the agent may call search multiple times before answering.
    question = "How do I run Ollama locally?"
    result = faq_agent.run_sync(question, deps=deps)

    print("\nQuestion:")
    print(question)

    print("\nAnswer:")
    print(result.output)


if __name__ == '__main__':
    main()
