"""Sandboxed data tools exposed to the analyst agent.

Each tool returns a JSON-safe dict: {"ok": True, ...} on success or
{"ok": False, "error": "..."} so the model can see and correct its own mistakes.
"""
import datetime
import decimal
import math
import pathlib
import re

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MAX_SQL_ROWS = 100
MAX_CHART_POINTS = 500

READ_ONLY_CONFIG = {
    "enable_external_access": "false",
    "autoload_known_extensions": "false",
    "autoinstall_known_extensions": "false",
    "allow_community_extensions": "false",
    "allow_unsigned_extensions": "false",
    "lock_configuration": "true",
    "memory_limit": "512MB",
    "threads": "2",
}


def load_csvs(db_file, csv_paths):
    """Create (or replace) one table per CSV using a short-lived writable connection."""
    setup = duckdb.connect(str(db_file))
    try:
        for table, path in csv_paths.items():
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table):
                raise ValueError(f"Invalid table name: {table}")
            literal = "'" + str(path).replace("'", "''") + "'"
            setup.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM read_csv_auto({literal})")
    finally:
        setup.close()


def connect_read_only(db_file):
    """Open the database read-only with external access and extensions disabled."""
    return duckdb.connect(str(db_file), read_only=True, config=READ_ONLY_CONFIG)


class AnalystTools:
    """The four tools the agent can call, bound to one read-only connection."""

    def __init__(self, con, chart_dir="charts", report_dir="."):
        self.con = con
        self.chart_dir = pathlib.Path(chart_dir)
        self.chart_dir.mkdir(parents=True, exist_ok=True)
        self.report_dir = pathlib.Path(report_dir)

    def functions(self):
        return {
            "describe_database": self.describe_database,
            "run_sql": self.run_sql,
            "create_chart": self.create_chart,
            "create_report": self.create_report,
        }

    def describe_database(self, table: str | None = None) -> dict:
        """List DuckDB tables or describe a specific table."""
        try:
            # Discover available tables.
            tables = self.con.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'main'
                  AND table_type IN ('BASE TABLE', 'VIEW')
                ORDER BY table_name
            """).fetchall()

            table_names = [row[0] for row in tables]

            if table is not None and table not in table_names:
                return {
                    "ok": False,
                    "error": f"Unknown table: {table}",
                    "available_tables": table_names,
                }

            def row_count(name):
                # Names are checked against the database catalog.
                quoted = '"' + name.replace('"', '""') + '"'
                return self.con.execute(
                    f"SELECT COUNT(*) FROM {quoted}"
                ).fetchone()[0]

            # No table specified: list all tables.
            if table is None:
                return {
                    "ok": True,
                    "tables": [
                        {
                            "name": name,
                            "row_count": row_count(name),
                        }
                        for name in table_names
                    ],
                }

            # Describe the specified table.
            columns = self.con.execute("""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_schema = 'main'
                  AND table_name = ?
                ORDER BY ordinal_position
            """, [table]).fetchall()

            return {
                "ok": True,
                "table": table,
                "row_count": row_count(table),
                "columns": [
                    {"name": name, "type": dtype}
                    for name, dtype in columns
                ],
            }

        except Exception as e:
            return {"ok": False, "error": str(e)}

    def _execute_select(self, query, max_rows):
        """
        Execute one SELECT statement against DuckDB.

        Returns (columns, rows, truncated).

        Raises an exception for invalid SQL or
        disallowed statement types.
        """
        if not isinstance(query, str) or not query.strip():
            raise ValueError("SQL query must be a nonempty string.")

        statements = self.con.extract_statements(query)

        if (len(statements) != 1 or
            statements[0].type != duckdb.StatementType.SELECT):
            raise ValueError("Only one SELECT statement is allowed.")

        result = self.con.execute(query)
        columns = [col[0] for col in result.description]

        if len(set(columns)) != len(columns):
            raise ValueError(
                "Duplicate column names. Use SQL aliases."
            )

        # Fetch one extra row to detect truncation.
        rows = result.fetchmany(max_rows + 1)
        truncated = len(rows) > max_rows

        return columns, rows[:max_rows], truncated


    def run_sql(self, query: str) -> dict:
        """
        Execute a read-only DuckDB SELECT query.

        Returns up to 100 rows as JSON-compatible data.
        """
        try:
            columns, rows, truncated = self._execute_select(
                query, MAX_SQL_ROWS
            )

            return {
                "ok": True,
                "columns": columns,
                "rows": [
                    {
                        col: _json_value(value)
                        for col, value in zip(columns, row)
                    }
                    for row in rows
                ],
                "row_count": len(rows),
                "truncated": truncated,
            }

        except Exception as e:
            return {
                "ok": False,
                "error": str(e),
            }

    def create_chart(self,
        query: str,
        filename: str,
        chart_type: str = "plot",
        fmt: str = "-o",
        title: str = "",
        xlabel: str = "",
        ylabel: str = "",
        rotation: int = 0,
    ) -> dict:
        """
        Execute SQL returning columns x and y, then plot.

        chart_type:
            "plot" -> matplotlib.pyplot.plot(x, y, fmt)
            "bar"  -> matplotlib.pyplot.bar(x, y)

        Saves the result as a PNG in the charts directory.
        """
        fig = None

        try:
            if chart_type not in ("plot", "bar"):
                raise ValueError(
                    "chart_type must be 'plot' or 'bar'."
                )

            if not isinstance(filename, str) or not re.fullmatch(
                r"[A-Za-z0-9][A-Za-z0-9_.-]*\.png", filename
            ):
                raise ValueError(
                    "filename must be a simple PNG filename."
                )

            if not -90 <= rotation <= 90:
                raise ValueError(
                    "rotation must be between -90 and 90."
                )

            columns, rows, truncated = self._execute_select(
                query, MAX_CHART_POINTS
            )

            if columns != ["x", "y"]:
                raise ValueError(
                    "Query must return exactly two columns "
                    "named x and y."
                )

            if truncated:
                raise ValueError(
                    "Too many points. Aggregate or filter "
                    "the query to at most 500 rows."
                )

            if not rows:
                raise ValueError("Query returned no data.")

            x = [row[0] for row in rows]
            y = [row[1] for row in rows]

            if any(v is None for v in x):
                raise ValueError("x contains NULL values.")

            if any(
                isinstance(v, bool)
                or not isinstance(v, (int, float, decimal.Decimal))
                or not math.isfinite(v)
                for v in y
            ):
                raise ValueError(
                    "y must contain finite numeric values."
                )

            # Thin wrapper around Matplotlib.
            fig = plt.figure(figsize=(8, 5))

            if chart_type == "plot":
                plt.plot(x, y, fmt)
            else:
                plt.bar(x, y)

            plt.title(title)
            plt.xlabel(xlabel)
            plt.ylabel(ylabel)
            plt.xticks(rotation=rotation)
            plt.tight_layout()

            path = self.chart_dir / filename
            plt.savefig(path)

            return {
                "ok": True,
                "filename": str(path),
                "chart_type": chart_type,
                "points_plotted": len(rows),
            }

        except Exception as e:
            return {
                "ok": False,
                "error": str(e),
            }

        finally:
            if fig is not None:
                plt.close(fig)

    def create_report(self, filename: str, text: str) -> dict:
        """Write Markdown text to a new or overwritten .md file."""
        try:
            if "/" in filename or "\\" in filename:
                raise ValueError("Filename must not contain slashes.")

            if not filename.endswith(".md"):
                raise ValueError("Filename must end in '.md'.")

            with open(self.report_dir / filename, "w", encoding="utf-8") as f:
                f.write(text)

            return {
                "ok": True,
                "filename": filename
            }

        except (ValueError, OSError) as e:
            return {
                "ok": False,
                "error": str(e)
            }


def _json_value(value):
    """Convert common DuckDB values to JSON-safe values."""
    if isinstance(value, (datetime.date, datetime.datetime, datetime.time)):
        return value.isoformat()
    if isinstance(value, decimal.Decimal):
        return float(value)
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, (list, tuple)):
        return [_json_value(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _json_value(v) for k, v in value.items()}
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)
