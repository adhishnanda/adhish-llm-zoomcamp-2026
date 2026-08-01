from dotenv import load_dotenv

load_dotenv()

from agent import faq_agent, SearchDeps
from ingest import build_index, load_faq_data

deps = SearchDeps(index=build_index(load_faq_data()))
result = faq_agent.run_sync("How do I run Ollama locally?", deps=deps)

print(result.usage)
