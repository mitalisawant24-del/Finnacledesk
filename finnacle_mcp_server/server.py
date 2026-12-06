"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


def _load_expense_claims(asker_id: str) -> list[dict]:
    """Load and return the expense claims of one employee, newest first.
    
    Reads data/expense_claims.csv, filters by employee_id, sorts by submitted_on descending.
    Skips any row with missing required fields and logs a warning to stderr.
    """
    import csv
    from pathlib import Path
    
    claims = []
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    try:
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Skip rows that don't match this employee
                if row.get("employee_id") != asker_id:
                    continue
                
                # Check all required fields are present and non-empty
                required_fields = ["claim_id", "employee_id", "expense_date", "vendor", 
                                   "category", "amount", "status", "submitted_on"]
                if not all(row.get(field) and row[field].strip() for field in required_fields):
                    logger.warning("Skipping claim with missing fields for %s: %s", asker_id, row.get("claim_id", "unknown"))
                    continue
                
                # Convert amount to number
                try:
                    amount = int(row["amount"])
                except ValueError:
                    logger.warning("Skipping claim with invalid amount for %s: %s", asker_id, row.get("claim_id"))
                    continue
                
                # Build the claim dictionary with all 8 fields
                claims.append({
                    "claim_id": row["claim_id"],
                    "employee_id": row["employee_id"],
                    "expense_date": row["expense_date"],
                    "vendor": row["vendor"],
                    "category": row["category"],
                    "amount": amount,
                    "status": row["status"],
                    "submitted_on": row["submitted_on"],
                })
    except FileNotFoundError:
        logger.error("Expense claims file not found: %s", csv_path)
        raise ValueError(f"Expense claims data file not found: {csv_path}")
    
    # Sort newest first by submitted_on (YYYY-MM-DD format sorts correctly as strings)
    claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    return claims


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool accepts no input."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Takes no input. The system identifies who is asking; the model cannot choose whose claims to retrieve.
    
    Returns: a JSON list of the asker's expense claims, newest first (by submitted_on date).
    Each claim is an object with these fields:
    - claim_id: the claim's unique ID, for example "EXP-0033"
    - employee_id: the employee who made the claim
    - expense_date: the date of the expense, YYYY-MM-DD format
    - vendor: where the expense was incurred
    - category: expense type such as "meal" or "local_conveyance"
    - amount: expense amount as a number, in rupees
    - status: approval status such as "pending" or "approved"
    - submitted_on: when the claim was submitted, YYYY-MM-DD format
    
    If the employee has no claims, returns an empty list [].
    """
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker_id:
        raise ValueError("No asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    claims = _load_expense_claims(asker_id)
    return json.dumps(claims, ensure_ascii=False)

