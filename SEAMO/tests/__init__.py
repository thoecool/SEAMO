# SEAMO Testing Framework
# Comprehensive test suite for the SEAMO AI Math Tutor system

import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# Test configuration
TEST_CONFIG = {
    'database_url': 'sqlite:///test_seamo.db',
    'test_data_dir': os.path.join(os.path.dirname(__file__), 'data'),
    'ui_test_timeout': 30,
    'api_test_timeout': 10
}