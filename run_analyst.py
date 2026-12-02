"""Command-line entry point.

Usage:
    export OPENAI_API_KEY=...
    python run_analyst.py --data-dir data "How many districts are there?"
    python run_analyst.py --data-dir data --prompt-file prompts/safety_report.txt
"""
import argparse
import pathlib

import openai

from sql_analyst import AnalystTools, connect_read_only, load_csvs, run_analyst


def main():
    parser = argparse.ArgumentParser(description="Run the SQL analyst agent on a folder of CSVs.")
    parser.add_argument("prompt", nargs="?", help="Question or task for the agent.")
    parser.add_argument("--prompt-file", help="Read the prompt from a text file instead.")
    parser.add_argument("--data-dir", default="data", help="Folder of CSVs; each becomes a table.")
    parser.add_argument("--db", default="city_services.duckdb")
    parser.add_argument("--model", default="gpt-6-luna")
    parser.add_argument("--max-steps", type=int, default=30)
    parser.add_argument("--log", default="logs/analyst_log.jsonl")
    args = parser.parse_args()

    prompt = pathlib.Path(args.prompt_file).read_text() if args.prompt_file else args.prompt
    if not prompt:
        parser.error("Provide a prompt or --prompt-file.")

    csvs = {p.stem: p for p in sorted(pathlib.Path(args.data_dir).glob("*.csv"))}
    if not csvs:
        parser.error(f"No CSV files found in {args.data_dir}")
    load_csvs(args.db, csvs)

    pathlib.Path(args.log).parent.mkdir(parents=True, exist_ok=True)
    con = connect_read_only(args.db)
    try:
        tools = AnalystTools(con)
        answer = run_analyst(openai.OpenAI(), tools.functions(), prompt, model=args.model,
                             max_steps=args.max_steps, log_filename=args.log)
    finally:
        con.close()
    print(answer)


if __name__ == "__main__":
    main()
