from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    ConsoleSpanExporter,
    SimpleSpanProcessor,
)

# Configure OpenTelemetry before importing starter.
provider = TracerProvider()
provider.add_span_processor(
    SimpleSpanProcessor(ConsoleSpanExporter())
)
trace.set_tracer_provider(provider)

tracer = trace.get_tracer("llm-zoomcamp")

from rag_helper import RAGBase
from starter import index, client


class RAGTraced(RAGBase):
    def search(self, query, num_results=5):
        with tracer.start_as_current_span("search"):
            return super().search(query, num_results=num_results)

    def llm(self, prompt):
        with tracer.start_as_current_span("llm") as span:
            response = super().llm(prompt)
            usage = response.usage

            input_tokens = usage.input_tokens
            output_tokens = usage.output_tokens

            span.set_attribute("input_tokens", usage.input_tokens)
            span.set_attribute("output_tokens", usage.output_tokens)

            input_cost_per_million = 0.75
            output_cost_per_million = 4.50

            cost = (
                input_tokens * input_cost_per_million / 1_000_000
                + output_tokens * output_cost_per_million / 1_000_000
            )

            span.set_attribute("cost", cost)


        return response        

    def rag(self, query):
        with tracer.start_as_current_span("rag"):
            return super().rag(query)


rag = RAGTraced(
    index=index,
    llm_client=client,
)

query = "How does the agentic loop keep calling the model until it stops?"
answer = rag.rag(query)

print("\nANSWER:")
print(answer)