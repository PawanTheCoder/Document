"""
Tests Package - Contains all unit tests
"""

import unittest
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Test configuration
TEST_DATA_DIR = os.path.join(os.path.dirname(__file__), 'test_data')

def create_test_data():
    """Create test data directory and sample files."""
    os.makedirs(TEST_DATA_DIR, exist_ok=True)
    # Create sample test files here

def cleanup_test_data():
    """Remove test data directory."""
    import shutil
    if os.path.exists(TEST_DATA_DIR):
        shutil.rmtree(TEST_DATA_DIR)

__all__ = [
    'TEST_DATA_DIR',
    'create_test_data',
    'cleanup_test_data'
]