"""JSON-schema tool definitions sent to the Responses API (strict mode)."""

TOOLS = [
    {
        "type": "function",
        "name": "describe_database",
        "description": (
            "List the available DuckDB tables or describe the "
            "columns and types of a specified table. "
            "Use this tool to discover the database structure "
            "before writing SQL queries."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "table": {
                    "type": ["string", "null"],
                    "description": (
                        "Name of the table to describe, "
                        "or null to list all tables."
                    )
                }
            },
            "required": ["table"],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "run_sql",
        "description": (
            "Execute a read-only DuckDB SQL SELECT query. "
            "Returns up to 100 rows of results as JSON. Use this to perform data calculations, "
            "grouping, and filtering to answer questions."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The single SQL SELECT query to run against DuckDB."
                }
            },
            "required": ["query"],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "create_chart",
        "description": (
            "Execute a SQL query returning exactly two columns named 'x' and 'y', "
            "and save a plot of the results as a PNG file. Limit rows to at most 500."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "SQL SELECT query returning exactly two columns: 'x' (categorical/date) and 'y' (numeric)."
                },
                "filename": {
                    "type": "string",
                    "description": "A simple file name ending with .png, e.g. 'sales_by_day.png'."
                },
                "chart_type": {
                    "type": "string",
                    "enum": ["plot", "bar"],
                    "description": "The type of chart to produce."
                },
                "fmt": {
                    "type": "string",
                    "description": "The plot format string (default is '-o'). Only applicable if chart_type is 'plot'."
                },
                "title": {
                    "type": "string",
                    "description": "The title of the chart."
                },
                "xlabel": {
                    "type": "string",
                    "description": "The label for the x-axis."
                },
                "ylabel": {
                    "type": "string",
                    "description": "The label for the y-axis."
                },
                "rotation": {
                    "type": "integer",
                    "description": "The rotation angle for the x-axis tick labels, from -90 to 90."
                }
            },
            "required": ["query", "filename", "chart_type", "fmt", "title", "xlabel", "ylabel", "rotation"],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "create_report",
        "description": (
            "Write markdown text to a new or overwritten file ending with .md. "
            "Use this to save your final analysis and findings."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "The destination .md filename. Slashes are not allowed."
                },
                "text": {
                    "type": "string",
                    "description": "The complete report content in Markdown formatting."
                }
            },
            "required": ["filename", "text"],
            "additionalProperties": False
        },
        "strict": True
    }
]
