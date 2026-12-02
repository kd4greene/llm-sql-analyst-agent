"""Agent loop: the model chooses tools, results are fed back, and every step is logged."""
import datetime
import json
import time
import uuid

from .tool_schemas import TOOLS

INSTRUCTIONS = (
    "You are an expert city service data analyst.\n\n"
    "Your goal is to investigate city service requests, identify patterns, "
    "generate visualizations, and write a detailed, professional report.\n\n"
    "Core Rules:\n"
    "1. Discovery First: Always use `describe_database` to understand the table "
    "structures and schemas before executing any SQL queries.\n"
    "2. Verify with SQL: Use the `run_sql` tool to fetch, aggregate, or filter "
    "data to verify hypothesis, retrieve quantitative numbers, and analyze metrics.\n"
    "3. Generate Charts: Use the `create_chart` tool to plot exactly two columns (x and y) "
    "for key metrics (e.g., requests per district, trends over time, or categories).\n"
    "4. Create Report: Use the `create_report` tool to write your final markdown findings to a file.\n"
    "5. Be rigorous, objective, and only use facts from the tools (do not hallucinate numbers)."
)

DEFAULT_MODEL = "gpt-6-luna"


def log_event(file, event, **data):
    """Append one JSON event to an open log file."""
    record = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "event": event,
        **data,
    }
    file.write(json.dumps(record, default=str) + "\n")
    file.flush()


def run_analyst(client, functions, prompt, model=DEFAULT_MODEL, max_steps=30,
                log_filename="analyst_log.jsonl", instructions=INSTRUCTIONS):
    """Run the tool-calling loop until the model answers without tool calls.

    Returns the final answer text. Raises RuntimeError on a failed response
    or if max_steps is exceeded.
    """
    run_id = str(uuid.uuid4())
    previous_response_id = None
    next_input = prompt

    total_tokens = 0
    total_tool_calls = 0

    with open(log_filename, "a", encoding="utf-8") as log:

        def record(event, **data):
            log_event(log, event, run_id=run_id, **data)

        record("run_start", prompt=prompt, model=model)

        for step in range(1, max_steps + 1):
            # Call the model.
            start = time.perf_counter()

            try:
                kwargs = {}
                if previous_response_id is not None:
                    kwargs["previous_response_id"] = previous_response_id

                response = client.responses.create(
                    model=model,
                    input=next_input,
                    tools=TOOLS,
                    instructions=instructions,
                    **kwargs,
                )
            except Exception as e:
                record("api_error", step=step, error=str(e))
                raise

            elapsed = time.perf_counter() - start

            usage = response.usage
            if usage is not None:
                total_tokens += usage.total_tokens

            record(
                "model_response",
                step=step,
                response_id=response.id,
                status=response.status,
                elapsed_seconds=elapsed,
                input_tokens=usage.input_tokens if usage else None,
                output_tokens=usage.output_tokens if usage else None,
            )

            if response.status != "completed":
                record("run_end", status=response.status)
                raise RuntimeError(
                    f"Model response status: {response.status}"
                )

            calls = [
                item for item in response.output
                if item.type == "function_call"
            ]

            # The agent has finished.
            if not calls:
                answer = response.output_text

                record(
                    "run_end",
                    status="completed",
                    answer=answer,
                    total_tokens=total_tokens,
                    total_tool_calls=total_tool_calls,
                )

                return answer

            # Execute all requested tool calls.
            outputs = []

            for call in calls:
                total_tool_calls += 1

                record(
                    "tool_call",
                    step=step,
                    call_id=call.call_id,
                    name=call.name,
                    arguments=call.arguments,
                )

                start = time.perf_counter()

                try:
                    args = json.loads(call.arguments)
                    result = functions[call.name](**args)
                except Exception as e:
                    result = {"ok": False, "error": str(e)}

                elapsed = time.perf_counter() - start

                record(
                    "tool_result",
                    step=step,
                    call_id=call.call_id,
                    name=call.name,
                    result=result,
                    elapsed_seconds=elapsed,
                )

                outputs.append({
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": json.dumps(result, default=str),
                })

            # Continue the conversation using the tool results.
            previous_response_id = response.id
            next_input = outputs

        record(
            "run_end",
            status="max_steps_exceeded",
            total_tokens=total_tokens,
            total_tool_calls=total_tool_calls,
        )

        raise RuntimeError("Agent exceeded maximum steps.")
