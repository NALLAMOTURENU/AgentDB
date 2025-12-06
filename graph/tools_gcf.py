"""
Control MCP Tools - Google Cloud Functions Edition
All tools execute as serverless Cloud Functions for infinite scalability.
"""

import os
import requests
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv
from langchain_core.tools import tool

# Load environment variables
load_dotenv()

# GCF Configuration
GCF_ENDPOINT_BASE = os.getenv("GCF_ENDPOINT_BASE", "")

if not GCF_ENDPOINT_BASE:
    raise ValueError(
        "GCF_ENDPOINT_BASE is not set. "
        "Please set GCF_ENDPOINT_BASE in your .env file to your Cloud Functions URL base.\n"
        "Example: GCF_ENDPOINT_BASE=https://us-central1-your-project.cloudfunctions.net"
    )

# Timeout for HTTP requests (in seconds)
REQUEST_TIMEOUT = 30


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def call_gcf_endpoint(function_name: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Call a Google Cloud Function endpoint with the given payload.
    
    Args:
        function_name: Name of the Cloud Function (e.g., "query_database")
        payload: JSON payload to send
    
    Returns:
        Response JSON from the Cloud Function
    """
    url = f"{GCF_ENDPOINT_BASE}/{function_name}"
    
    try:
        response = requests.post(
            url,
            json=payload,
            timeout=REQUEST_TIMEOUT,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        return response.json()
        
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": f"Request to {function_name} timed out after {REQUEST_TIMEOUT}s"
        }
    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "error": f"HTTP request error: {str(e)}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error calling {function_name}: {str(e)}"
        }


def format_gcf_response(result: Dict[str, Any], function_name: str) -> str:
    """
    Format the GCF response into a human-readable string.
    
    Args:
        result: Response from GCF
        function_name: Name of the function that was called
    
    Returns:
        Formatted string response
    """
    if not result.get("success", False):
        error_msg = result.get("error", "Unknown error")
        return f"Error calling {function_name}: {error_msg}"
    
    # Return the message if available, otherwise format the data
    if "message" in result:
        message = result["message"]
        if "data" in result and result["data"]:
            return f"{message}\n{result['data']}"
        return message
    
    # Fallback to raw result
    return str(result)


# ============================================================================
# CONTROL MCP TOOLS - GCF Edition
# ============================================================================

@tool
def query_database(table_name: str, filters: Optional[Dict[str, Any]] = None, limit: int = 10) -> str:
    """
    Query data from a Supabase table with optional filters.
    Uses Google Cloud Functions for serverless execution.
    
    Args:
        table_name: Name of the table to query (e.g., "users", "products", "orders")
        filters: Optional dictionary of column:value pairs to filter results
        limit: Maximum number of records to return (default: 10)
    
    Returns:
        A formatted string containing the query results or error message
    
    Example:
        query_database("users", {"status": "active"}, limit=5)
    """
    payload = {
        "table_name": table_name,
        "filters": filters or {},
        "limit": limit
    }
    
    result = call_gcf_endpoint("query_database", payload)
    return format_gcf_response(result, "query_database")


@tool
def insert_record(table_name: str, data: Dict[str, Any]) -> str:
    """
    Insert a new record into a Supabase table.
    Uses Google Cloud Functions for serverless execution.
    
    Args:
        table_name: Name of the table to insert into
        data: Dictionary containing the record data (column:value pairs)
    
    Returns:
        A formatted string confirming insertion or describing the error
    
    Example:
        insert_record("users", {"name": "John Doe", "email": "john@example.com", "status": "active"})
    """
    payload = {
        "table_name": table_name,
        "data": data
    }
    
    result = call_gcf_endpoint("insert_record", payload)
    return format_gcf_response(result, "insert_record")


@tool
def update_record(table_name: str, record_id: str, updates: Dict[str, Any], id_column: str = "id") -> str:
    """
    Update an existing record in a Supabase table.
    Uses Google Cloud Functions for serverless execution.
    
    Args:
        table_name: Name of the table to update
        record_id: The ID of the record to update
        updates: Dictionary containing the fields to update (column:value pairs)
        id_column: Name of the ID column (default: "id")
    
    Returns:
        A formatted string confirming the update or describing the error
    
    Example:
        update_record("users", "123", {"status": "inactive", "last_login": "2025-12-05"})
    """
    payload = {
        "table_name": table_name,
        "record_id": record_id,
        "updates": updates,
        "id_column": id_column
    }
    
    result = call_gcf_endpoint("update_record", payload)
    return format_gcf_response(result, "update_record")


@tool
def delete_record(table_name: str, record_id: str, id_column: str = "id") -> str:
    """
    Delete a record from a Supabase table.
    Uses Google Cloud Functions for serverless execution.
    
    Args:
        table_name: Name of the table to delete from
        record_id: The ID of the record to delete
        id_column: Name of the ID column (default: "id")
    
    Returns:
        A formatted string confirming deletion or describing the error
    
    Example:
        delete_record("users", "123")
    """
    payload = {
        "table_name": table_name,
        "record_id": record_id,
        "id_column": id_column
    }
    
    result = call_gcf_endpoint("delete_record", payload)
    return format_gcf_response(result, "delete_record")


@tool
def list_tables() -> str:
    """
    List all available tables in the Supabase database.
    Uses Google Cloud Functions for serverless execution.
    
    Returns:
        A formatted string containing table names or error message
    """
    result = call_gcf_endpoint("list_tables", {})
    
    if result.get("success") and "tables" in result:
        tables = result["tables"]
        if tables:
            return f"Available tables ({len(tables)}): {', '.join(tables)}"
        return "No tables found in the database."
    
    return format_gcf_response(result, "list_tables")


@tool
def count_records(table_name: str, filters: Optional[Dict[str, Any]] = None) -> str:
    """
    Count the number of records in a table with optional filters.
    Uses Google Cloud Functions for serverless execution.
    
    Args:
        table_name: Name of the table to count records from
        filters: Optional dictionary of column:value pairs to filter results
    
    Returns:
        A formatted string containing the count or error message
    
    Example:
        count_records("users", {"status": "active"})
    """
    payload = {
        "table_name": table_name,
        "filters": filters or {}
    }
    
    result = call_gcf_endpoint("count_records", payload)
    return format_gcf_response(result, "count_records")


# ============================================================================
# Tool Collection - Export all tools for the agent
# ============================================================================

# List of all available tools for the agent
ALL_TOOLS = [
    query_database,
    insert_record,
    update_record,
    delete_record,
    list_tables,
    count_records,
]

