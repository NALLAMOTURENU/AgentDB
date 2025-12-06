"""
Google Cloud Functions - Serverless Tool Execution Layer
This module implements all 6 MCP tools as separate Cloud Function endpoints.
Each function receives HTTP requests from the main app and executes database operations.
"""

import os
import json
import functions_framework
from flask import jsonify
from supabase import create_client, Client
from typing import Dict, Any, Optional

# Initialize Supabase client
# These will be set as environment variables in GCF
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("WARNING: Missing Supabase credentials in environment variables")
    supabase = None
else:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def validate_supabase():
    """Validate that Supabase client is initialized"""
    if supabase is None:
        return {
            "success": False,
            "error": "Supabase client not initialized. Check environment variables."
        }, 500
    return None


def parse_request_data(request):
    """Parse JSON data from request"""
    try:
        request_json = request.get_json(silent=True)
        if request_json is None:
            return None, {"success": False, "error": "Invalid JSON in request body"}, 400
        return request_json, None, None
    except Exception as e:
        return None, {"success": False, "error": f"Error parsing request: {str(e)}"}, 400


# ============================================================================
# CLOUD FUNCTION ENDPOINTS
# ============================================================================

@functions_framework.http
def query_database(request):
    """
    Query data from a Supabase table with optional filters.
    
    Expected JSON body:
    {
        "table_name": "users",
        "filters": {"status": "active"},  // optional
        "limit": 10  // optional, defaults to 10
    }
    """
    # Enable CORS
    if request.method == 'OPTIONS':
        headers = {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'POST',
            'Access-Control-Allow-Headers': 'Content-Type',
        }
        return ('', 204, headers)
    
    headers = {'Access-Control-Allow-Origin': '*'}
    
    # Validate Supabase
    error_response = validate_supabase()
    if error_response:
        return jsonify(error_response[0]), error_response[1]
    
    # Parse request
    data, error, status = parse_request_data(request)
    if error:
        return jsonify(error), status
    
    # Extract parameters
    table_name = data.get("table_name")
    filters = data.get("filters", {})
    limit = data.get("limit", 10)
    
    if not table_name:
        return jsonify({"success": False, "error": "table_name is required"}), 400
    
    try:
        query = supabase.table(table_name).select("*")
        
        # Apply filters
        if filters:
            for column, value in filters.items():
                query = query.eq(column, value)
        
        # Execute with limit
        response = query.limit(limit).execute()
        
        if response.data:
            return jsonify({
                "success": True,
                "data": response.data,
                "count": len(response.data),
                "message": f"Found {len(response.data)} records"
            }), 200, headers
        else:
            return jsonify({
                "success": True,
                "data": [],
                "count": 0,
                "message": f"No records found in table '{table_name}'"
            }), 200, headers
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Database query error: {str(e)}"
        }), 500, headers


@functions_framework.http
def insert_record(request):
    """
    Insert a new record into a Supabase table.
    
    Expected JSON body:
    {
        "table_name": "users",
        "data": {"name": "John", "email": "john@example.com"}
    }
    """
    if request.method == 'OPTIONS':
        headers = {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'POST',
            'Access-Control-Allow-Headers': 'Content-Type',
        }
        return ('', 204, headers)
    
    headers = {'Access-Control-Allow-Origin': '*'}
    
    error_response = validate_supabase()
    if error_response:
        return jsonify(error_response[0]), error_response[1]
    
    data, error, status = parse_request_data(request)
    if error:
        return jsonify(error), status
    
    table_name = data.get("table_name")
    record_data = data.get("data")
    
    if not table_name or not record_data:
        return jsonify({
            "success": False,
            "error": "table_name and data are required"
        }), 400
    
    try:
        response = supabase.table(table_name).insert(record_data).execute()
        
        if response.data:
            return jsonify({
                "success": True,
                "data": response.data,
                "message": f"Successfully inserted record into '{table_name}'"
            }), 200, headers
        else:
            return jsonify({
                "success": True,
                "message": f"Record inserted but no data returned from '{table_name}'"
            }), 200, headers
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Insert error: {str(e)}"
        }), 500, headers


@functions_framework.http
def update_record(request):
    """
    Update an existing record in a Supabase table.
    
    Expected JSON body:
    {
        "table_name": "users",
        "record_id": "123",
        "updates": {"status": "inactive"},
        "id_column": "id"  // optional, defaults to "id"
    }
    """
    if request.method == 'OPTIONS':
        headers = {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'POST',
            'Access-Control-Allow-Headers': 'Content-Type',
        }
        return ('', 204, headers)
    
    headers = {'Access-Control-Allow-Origin': '*'}
    
    error_response = validate_supabase()
    if error_response:
        return jsonify(error_response[0]), error_response[1]
    
    data, error, status = parse_request_data(request)
    if error:
        return jsonify(error), status
    
    table_name = data.get("table_name")
    record_id = data.get("record_id")
    updates = data.get("updates")
    id_column = data.get("id_column", "id")
    
    if not table_name or not record_id or not updates:
        return jsonify({
            "success": False,
            "error": "table_name, record_id, and updates are required"
        }), 400
    
    try:
        response = supabase.table(table_name).update(updates).eq(id_column, record_id).execute()
        
        if response.data:
            return jsonify({
                "success": True,
                "data": response.data,
                "message": f"Successfully updated record {record_id} in '{table_name}'"
            }), 200, headers
        else:
            return jsonify({
                "success": False,
                "error": f"No record found with {id_column}={record_id} in '{table_name}'"
            }), 404, headers
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Update error: {str(e)}"
        }), 500, headers


@functions_framework.http
def delete_record(request):
    """
    Delete a record from a Supabase table.
    
    Expected JSON body:
    {
        "table_name": "users",
        "record_id": "123",
        "id_column": "id"  // optional, defaults to "id"
    }
    """
    if request.method == 'OPTIONS':
        headers = {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'POST',
            'Access-Control-Allow-Headers': 'Content-Type',
        }
        return ('', 204, headers)
    
    headers = {'Access-Control-Allow-Origin': '*'}
    
    error_response = validate_supabase()
    if error_response:
        return jsonify(error_response[0]), error_response[1]
    
    data, error, status = parse_request_data(request)
    if error:
        return jsonify(error), status
    
    table_name = data.get("table_name")
    record_id = data.get("record_id")
    id_column = data.get("id_column", "id")
    
    if not table_name or not record_id:
        return jsonify({
            "success": False,
            "error": "table_name and record_id are required"
        }), 400
    
    try:
        response = supabase.table(table_name).delete().eq(id_column, record_id).execute()
        
        if response.data:
            return jsonify({
                "success": True,
                "data": response.data,
                "message": f"Successfully deleted record {record_id} from '{table_name}'"
            }), 200, headers
        else:
            return jsonify({
                "success": False,
                "error": f"No record found with {id_column}={record_id} in '{table_name}'"
            }), 404, headers
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Delete error: {str(e)}"
        }), 500, headers


@functions_framework.http
def list_tables(request):
    """
    List all available tables in the Supabase database.
    
    No parameters required.
    """
    if request.method == 'OPTIONS':
        headers = {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET, POST',
            'Access-Control-Allow-Headers': 'Content-Type',
        }
        return ('', 204, headers)
    
    headers = {'Access-Control-Allow-Origin': '*'}
    
    error_response = validate_supabase()
    if error_response:
        return jsonify(error_response[0]), error_response[1]
    
    try:
        # Query PostgreSQL information_schema
        response = supabase.table("information_schema.tables").select("table_name").eq("table_schema", "public").execute()
        
        if response.data:
            tables = [row["table_name"] for row in response.data]
            return jsonify({
                "success": True,
                "tables": tables,
                "count": len(tables),
                "message": f"Found {len(tables)} tables"
            }), 200, headers
        else:
            return jsonify({
                "success": True,
                "tables": [],
                "count": 0,
                "message": "No tables found"
            }), 200, headers
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Error listing tables: {str(e)}",
            "message": "You may need to manually specify table names"
        }), 500, headers


@functions_framework.http
def count_records(request):
    """
    Count the number of records in a table with optional filters.
    
    Expected JSON body:
    {
        "table_name": "users",
        "filters": {"status": "active"}  // optional
    }
    """
    if request.method == 'OPTIONS':
        headers = {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'POST',
            'Access-Control-Allow-Headers': 'Content-Type',
        }
        return ('', 204, headers)
    
    headers = {'Access-Control-Allow-Origin': '*'}
    
    error_response = validate_supabase()
    if error_response:
        return jsonify(error_response[0]), error_response[1]
    
    data, error, status = parse_request_data(request)
    if error:
        return jsonify(error), status
    
    table_name = data.get("table_name")
    filters = data.get("filters", {})
    
    if not table_name:
        return jsonify({
            "success": False,
            "error": "table_name is required"
        }), 400
    
    try:
        query = supabase.table(table_name).select("*", count="exact")
        
        # Apply filters
        if filters:
            for column, value in filters.items():
                query = query.eq(column, value)
        
        response = query.execute()
        count = response.count if hasattr(response, 'count') else len(response.data)
        
        filter_text = f" with filters {filters}" if filters else ""
        return jsonify({
            "success": True,
            "count": count,
            "message": f"Table '{table_name}'{filter_text} has {count} records"
        }), 200, headers
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Count error: {str(e)}"
        }), 500, headers


# ============================================================================
# HEALTH CHECK
# ============================================================================

@functions_framework.http
def health_check(request):
    """Simple health check endpoint"""
    if request.method == 'OPTIONS':
        headers = {
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET',
            'Access-Control-Allow-Headers': 'Content-Type',
        }
        return ('', 204, headers)
    
    headers = {'Access-Control-Allow-Origin': '*'}
    
    return jsonify({
        "success": True,
        "status": "healthy",
        "service": "MCP Tools Cloud Functions",
        "supabase_configured": supabase is not None
    }), 200, headers

