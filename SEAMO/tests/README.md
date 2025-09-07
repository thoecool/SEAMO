# SEAMO Testing Framework

Comprehensive testing suite for the SEAMO AI Math Tutor system, including UI tests, unit tests, integration tests, and performance testing.

## Overview

This testing framework provides:
- **UI Tests**: Automated browser testing using Selenium
- **Unit Tests**: Component-level testing for core functionality
- **Integration Tests**: API endpoints and database operations testing
- **Performance Tests**: Load testing and performance monitoring
- **Test Automation**: Automated test execution and reporting

## Quick Start

### 1. Install Dependencies

```bash
# Install testing dependencies
pip install -r tests/requirements.txt

# For UI testing, you'll also need browser drivers
# Chrome driver will be automatically managed by webdriver-manager
```

### 2. Run All Tests

```bash
# Run all test suites
python tests/run_tests.py

# Run specific test types
python tests/run_tests.py --tests unit integration

# Run with verbose output
python tests/run_tests.py --verbose
```

### 3. Run Individual Test Suites

```bash
# Unit tests only
python tests/test_unit.py

# Integration tests only
python tests/test_integration.py

# UI tests only (requires browser)
python tests/test_ui.py
```

## Test Structure

```
tests/
├── __init__.py              # Test configuration and utilities
├── test_ui.py              # UI/Browser testing with Selenium
├── test_unit.py            # Unit tests for core components
├── test_integration.py     # Integration and API testing
├── run_tests.py            # Main test runner script
├── requirements.txt        # Testing dependencies
├── README.md              # This file
└── test_results.json      # Generated test results (after running)
```

## Test Categories

### UI Tests (`test_ui.py`)

Automated browser testing covering:
- **Student Dashboard**: Navigation, learning sessions, progress tracking
- **Parent Dashboard**: Monitoring interface, activity reports
- **Accessibility**: Keyboard navigation, screen reader compatibility
- **Performance**: Page load times, JavaScript error detection
- **Responsive Design**: Mobile and desktop layouts

**Requirements:**
- Chrome or Firefox browser
- Selenium WebDriver
- Running SEAMO UI server

### Unit Tests (`test_unit.py`)

Component-level testing for:
- **SEAMO Core**: System initialization and configuration
- **Tutor Agent**: Problem generation and answer evaluation
- **Curriculum Agent**: Learning path generation
- **Assessment Agent**: Progress calculation and difficulty adjustment
- **Student Memory**: Data storage and retrieval
- **Math Tools**: Mathematical operations and validations
- **Data Validation**: Input validation and sanitization
- **Error Handling**: Exception handling and recovery

### Integration Tests (`test_integration.py`)

End-to-end testing covering:
- **API Endpoints**: RESTful API testing
- **Database Operations**: CRUD operations and data integrity
- **System Workflows**: Complete learning session workflows
- **Performance**: Concurrent user simulation and load testing

### Performance Tests

Included in integration tests:
- **Concurrent Users**: Multi-user session simulation
- **Database Performance**: Large dataset operations
- **Response Times**: API endpoint performance
- **Memory Usage**: Resource consumption monitoring

## Configuration

### Test Configuration (`tests/__init__.py`)

```python
TEST_CONFIG = {
    'database_url': 'sqlite:///test_seamo.db',
    'test_data_dir': 'tests/data',
    'ui_test_timeout': 30,
    'api_test_timeout': 10,
    'server_start_timeout': 30
}
```

### Environment Variables

- `SEAMO_TEST_MODE=1`: Enable test mode
- `SEAMO_DB_URL`: Override database URL for testing
- `SEAMO_LOG_LEVEL`: Set logging level (DEBUG, INFO, WARNING, ERROR)

## Running Tests

### Command Line Options

```bash
# Run specific test types
python tests/run_tests.py --tests unit          # Unit tests only
python tests/run_tests.py --tests integration  # Integration tests only
python tests/run_tests.py --tests ui           # UI tests only
python tests/run_tests.py --tests performance  # Performance tests only

# Run multiple test types
python tests/run_tests.py --tests unit integration ui

# Verbose output
python tests/run_tests.py --verbose
```

### Test Results

After running tests, results are saved to `tests/test_results.json`:

```json
{
  "timestamp": "2024-01-15T10:30:00",
  "test_suites": {
    "unit": {
      "duration": 15.2,
      "return_code": 0,
      "success": true
    },
    "integration": {
      "duration": 45.8,
      "return_code": 0,
      "success": true
    }
  },
  "summary": {
    "total_suites": 4,
    "successful_suites": 4,
    "success_rate": 100.0,
    "total_duration": 120.5
  }
}
```

## Test Data

### Sample Data

Tests use predefined sample data:
- **Students**: Test student profiles with various grade levels
- **Problems**: Math problems across different topics and difficulties
- **Sessions**: Learning session data with progress tracking
- **Progress**: Student progress and achievement data

### Mock Objects

Extensive use of mocks for:
- External API calls
- Database operations (when testing in isolation)
- File system operations
- Network requests

## Browser Testing Setup

### Chrome (Recommended)

```python
# Chrome options for headless testing
chrome_options = Options()
chrome_options.add_argument('--headless')
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')
```

### Firefox

```python
# Firefox options for headless testing
firefox_options = Options()
firefox_options.add_argument('--headless')
```

## Continuous Integration

### GitHub Actions Example

```yaml
name: SEAMO Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r tests/requirements.txt
    
    - name: Run tests
      run: |
        python tests/run_tests.py
```

## Troubleshooting

### Common Issues

1. **Browser Driver Issues**
   ```bash
   # Update webdriver-manager
   pip install --upgrade webdriver-manager
   ```

2. **Server Not Starting**
   - Check if port 5000 is available
   - Verify Flask dependencies are installed
   - Check firewall settings

3. **Database Connection Issues**
   - Ensure SQLite is available
   - Check file permissions for test database
   - Verify database schema is created

4. **Import Errors**
   ```bash
   # Ensure project root is in Python path
   export PYTHONPATH="${PYTHONPATH}:/path/to/seamo"
   ```

### Debug Mode

```bash
# Run with debug output
SEAMO_LOG_LEVEL=DEBUG python tests/run_tests.py --verbose
```

## Test Coverage

To generate coverage reports:

```bash
# Install coverage
pip install coverage

# Run tests with coverage
coverage run tests/run_tests.py

# Generate HTML report
coverage html

# View coverage report
open htmlcov/index.html
```

## Contributing

### Adding New Tests

1. **Unit Tests**: Add to `test_unit.py` in the appropriate test class
2. **Integration Tests**: Add to `test_integration.py`
3. **UI Tests**: Add to `test_ui.py` with proper page object patterns

### Test Naming Convention

- Test methods: `test_<functionality>_<expected_behavior>`
- Test classes: `<Component>Tests`
- Test files: `test_<category>.py`

### Best Practices

1. **Isolation**: Each test should be independent
2. **Cleanup**: Always clean up resources in tearDown methods
3. **Assertions**: Use descriptive assertion messages
4. **Mocking**: Mock external dependencies appropriately
5. **Data**: Use realistic but anonymized test data

## Performance Benchmarks

### Expected Performance

- **Unit Tests**: < 30 seconds total
- **Integration Tests**: < 2 minutes total
- **UI Tests**: < 5 minutes total
- **API Response Time**: < 200ms average
- **Database Queries**: < 50ms average

### Performance Monitoring

Tests include performance assertions to catch regressions:

```python
def test_api_response_time(self):
    start_time = time.time()
    response = self.make_api_request('GET', '/health')
    duration = time.time() - start_time
    
    self.assertLess(duration, 0.2)  # Should respond in < 200ms
```

## Support

For issues with the testing framework:

1. Check this README for common solutions
2. Review test output and error messages
3. Ensure all dependencies are installed correctly
4. Verify the SEAMO application is properly set up

---

**Note**: This testing framework is designed to work with the SEAMO AI Math Tutor system. Some tests may be skipped if certain components are not yet implemented.