"""
Test script for Google Cloud Functions
Run this locally to test functions before deployment
"""

import os
import sys
from dotenv import load_dotenv

# Add parent directory to path to import main
sys.path.insert(0, os.path.dirname(__file__))

# Load environment variables
load_dotenv("../.env")

# Import the functions
from main import (
    query_database,
    insert_record,
    update_record,
    delete_record,
    list_tables,
    count_records,
    health_check
)


class MockRequest:
    """Mock Flask request object for testing"""
    def __init__(self, json_data=None, method='POST'):
        self._json = json_data or {}
        self.method = method
    
    def get_json(self, silent=False):
        return self._json


def test_health_check():
    """Test health check endpoint"""
    print("\n" + "="*60)
    print("Testing: health_check")
    print("="*60)
    
    request = MockRequest(method='GET')
    result = health_check(request)
    print(f"Status: {result[1]}")
    print(f"Response: {result[0].get_json()}")


def test_list_tables():
    """Test list_tables endpoint"""
    print("\n" + "="*60)
    print("Testing: list_tables")
    print("="*60)
    
    request = MockRequest()
    result = list_tables(request)
    print(f"Status: {result[1]}")
    print(f"Response: {result[0].get_json()}")


def test_count_records():
    """Test count_records endpoint"""
    print("\n" + "="*60)
    print("Testing: count_records")
    print("="*60)
    
    request = MockRequest({
        "table_name": "users"  # Change to your actual table name
    })
    result = count_records(request)
    print(f"Status: {result[1]}")
    print(f"Response: {result[0].get_json()}")


def test_query_database():
    """Test query_database endpoint"""
    print("\n" + "="*60)
    print("Testing: query_database")
    print("="*60)
    
    request = MockRequest({
        "table_name": "users",  # Change to your actual table name
        "limit": 5
    })
    result = query_database(request)
    print(f"Status: {result[1]}")
    print(f"Response: {result[0].get_json()}")


def test_insert_record():
    """Test insert_record endpoint"""
    print("\n" + "="*60)
    print("Testing: insert_record")
    print("="*60)
    print("⚠️  WARNING: This will insert a test record into your database!")
    print("Press Enter to continue or Ctrl+C to skip...")
    input()
    
    request = MockRequest({
        "table_name": "users",  # Change to your actual table name
        "data": {
            "name": "Test User",
            "email": "test@example.com"
        }
    })
    result = insert_record(request)
    print(f"Status: {result[1]}")
    print(f"Response: {result[0].get_json()}")


def run_all_tests():
    """Run all test functions"""
    print("\n")
    print("="*60)
    print(" Google Cloud Functions - Local Test Suite")
    print("="*60)
    
    # Check environment
    print("\nEnvironment Check:")
    print(f"  SUPABASE_URL: {'✓ Set' if os.getenv('SUPABASE_URL') else '✗ Not Set'}")
    print(f"  SUPABASE_KEY: {'✓ Set' if os.getenv('SUPABASE_KEY') else '✗ Not Set'}")
    
    if not os.getenv('SUPABASE_URL') or not os.getenv('SUPABASE_KEY'):
        print("\n❌ Error: Supabase credentials not found!")
        print("Make sure ../.env has SUPABASE_URL and SUPABASE_KEY set.")
        return
    
    print("\n✓ Environment configured correctly")
    print("\nRunning tests...\n")
    
    # Run tests
    try:
        test_health_check()
        test_list_tables()
        test_count_records()
        test_query_database()
        
        # Optional: Insert test (requires confirmation)
        print("\n" + "="*60)
        print("Optional: Test insert_record")
        print("="*60)
        response = input("Run insert test? This will add data to your DB (y/n): ")
        if response.lower() == 'y':
            test_insert_record()
        
        print("\n" + "="*60)
        print(" ✓ All tests completed!")
        print("="*60)
        print("\nYou can now deploy with: ./deploy.sh")
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()

