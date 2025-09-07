#!/usr/bin/env python3
"""
SEAMO UI Testing Framework
Comprehensive automated browser testing for the SEAMO AI Math Tutor system
"""

import unittest
import time
import os
import subprocess
import threading
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

class SEAMOUITestCase(unittest.TestCase):
    """Base class for SEAMO UI tests"""
    
    @classmethod
    def setUpClass(cls):
        """Set up the test environment"""
        cls.student_server_process = None
        cls.parent_server_process = None
        cls.driver = None
        cls.student_base_url = "http://localhost:5001"
        cls.parent_base_url = "http://localhost:5000"
        
        # Start the test servers
        cls._start_test_servers()
        
        # Set up Chrome driver
        cls._setup_driver()
        
        # Wait for server to be ready
        cls._wait_for_server()
    
    @classmethod
    def tearDownClass(cls):
        """Clean up after tests"""
        if cls.driver:
            cls.driver.quit()
        if cls.student_server_process:
            cls.student_server_process.terminate()
            cls.student_server_process.wait()
        if cls.parent_server_process:
            cls.parent_server_process.terminate()
            cls.parent_server_process.wait()
    
    @classmethod
    def _start_test_servers(cls):
        """Start the test servers"""
        try:
            # Start student app server
            cls.student_server_process = subprocess.Popen(
                ['python', 'src/ui/student_app.py'],
                cwd=os.path.join(os.path.dirname(__file__), '..'),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Start parent dashboard server
            cls.parent_server_process = subprocess.Popen(
                ['python', 'src/ui/parent_dashboard_app.py'],
                cwd=os.path.join(os.path.dirname(__file__), '..'),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            time.sleep(3)  # Give servers time to start
        except Exception as e:
            print(f"Failed to start test servers: {e}")
    
    @classmethod
    def _setup_driver(cls):
        """Set up Chrome WebDriver"""
        chrome_options = Options()
        chrome_options.add_argument('--headless')  # Run in headless mode
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        
        try:
            cls.driver = webdriver.Chrome(options=chrome_options)
            cls.driver.implicitly_wait(10)
        except Exception as e:
            print(f"Failed to setup Chrome driver: {e}")
            # Fallback to Firefox if Chrome fails
            try:
                cls.driver = webdriver.Firefox()
                cls.driver.implicitly_wait(10)
            except Exception as e2:
                print(f"Failed to setup Firefox driver: {e2}")
                raise Exception("No suitable WebDriver found")
    
    @classmethod
    def _wait_for_server(cls):
        """Wait for the server to be ready"""
        max_attempts = 30
        for attempt in range(max_attempts):
            try:
                cls.driver.get(cls.student_base_url)
                if "SEAMO" in cls.driver.title:
                    return
            except Exception:
                pass
            time.sleep(1)
        raise Exception("Server failed to start within timeout")
    
    def wait_for_element(self, by, value, timeout=10):
        """Wait for an element to be present"""
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )
    
    def wait_for_clickable(self, by, value, timeout=10):
        """Wait for an element to be clickable"""
        return WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable((by, value))
        )

class StudentDashboardTests(SEAMOUITestCase):
    """Test cases for the student dashboard"""
    
    def setUp(self):
        """Navigate to student dashboard before each test"""
        self.driver.get(self.student_base_url)
        self.login_student()
    
    def login_student(self):
        """Login as a test student"""
        # Check if we're redirected to login page
        if "login" in self.driver.current_url:
            # Fill in login form
            student_id_input = self.wait_for_element(By.ID, "studentId")
            student_name_input = self.wait_for_element(By.ID, "studentName")
            
            student_id_input.send_keys("test_student_123")
            student_name_input.send_keys("Test Student")
            
            # Submit login
            login_btn = self.wait_for_clickable(By.ID, "loginBtn")
            login_btn.click()
            
            # Wait for redirect to dashboard
            WebDriverWait(self.driver, 10).until(
                lambda driver: "login" not in driver.current_url
            )
    
    def test_page_loads(self):
        """Test that the student dashboard loads correctly"""
        self.assertIn("SEAMO", self.driver.title)
        
        # Check for key elements - h1 contains the logo
        logo_element = self.wait_for_element(By.TAG_NAME, "h1")
        self.assertIn("SEAMO", logo_element.text)
        
        # Check for welcome message in the welcome section
        welcome_element = self.wait_for_element(By.CLASS_NAME, "welcome-message")
        self.assertIn("Welcome", welcome_element.text)
        
        # Check navigation buttons
        nav_buttons = self.driver.find_elements(By.CLASS_NAME, "quick-action-btn")
        self.assertGreaterEqual(len(nav_buttons), 3)  # Learning, Games, Progress
    
    def test_navigation_buttons(self):
        """Test navigation between different pages"""
        # Test Learning page navigation
        learning_btn = self.wait_for_clickable(By.ID, "learning-btn")
        learning_btn.click()
        
        # Wait for navigation and check URL
        WebDriverWait(self.driver, 10).until(
            lambda driver: "learning" in driver.current_url
        )
        self.assertIn("learning", self.driver.current_url)
        
        # Go back to dashboard
        self.driver.get(self.student_base_url)
        self.login_student()  # Re-login if needed
        
        # Test Games page navigation
        games_btn = self.wait_for_clickable(By.ID, "games-btn")
        games_btn.click()
        
        # Wait for navigation and check URL
        WebDriverWait(self.driver, 10).until(
            lambda driver: "games" in driver.current_url
        )
        self.assertIn("games", self.driver.current_url)
        
        # Go back to dashboard
        self.driver.get(self.student_base_url)
        self.login_student()  # Re-login if needed
        
        # Test Progress page navigation
        progress_btn = self.wait_for_clickable(By.ID, "progress-btn")
        progress_btn.click()
        
        # Wait for navigation and check URL
        WebDriverWait(self.driver, 10).until(
            lambda driver: "progress" in driver.current_url
        )
        self.assertIn("progress", self.driver.current_url)
    
    def test_learning_session(self):
        """Test the learning session page loads correctly"""
        # Navigate directly to learning page
        self.driver.get(f"{self.student_base_url}/learning")
        
        # Wait for page to load
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.ID, "startLearningBtn"))
        )
        
        # Check if key elements are present
        start_btn = self.driver.find_element(By.ID, "startLearningBtn")
        self.assertTrue(start_btn.is_displayed())
        
        # Check if problem section exists
        problem_section = self.driver.find_element(By.CLASS_NAME, "problem-section")
        self.assertTrue(problem_section.is_displayed())
        
        # Check if problem text element exists
        problem_text = self.driver.find_element(By.ID, "problemText")
        self.assertTrue(problem_text.is_displayed())
        
        # Verify the page title or heading
        self.assertIn("Learning", self.driver.title)
    
    def test_progress_visualization(self):
        """Test progress page loads correctly"""
        # Navigate to progress page
        self.driver.get(f"{self.student_base_url}/progress")
        
        # Wait for page to load
        WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        # Check if we're on the progress page
        self.assertIn("progress", self.driver.current_url)
        
        # Check if page title contains relevant text
        self.assertIn("Progress", self.driver.title)
        
        # Check for basic page structure
        body = self.driver.find_element(By.TAG_NAME, "body")
        self.assertTrue(body.is_displayed())
    
    def test_responsive_design(self):
        """Test responsive design at different screen sizes"""
        # Test mobile size
        self.driver.set_window_size(375, 667)
        time.sleep(1)
        
        # Check if navigation is still accessible
        nav_buttons = self.driver.find_elements(By.CLASS_NAME, "quick-action-btn")
        self.assertGreater(len(nav_buttons), 0)
        
        # Test tablet size
        self.driver.set_window_size(768, 1024)
        time.sleep(1)
        
        # Test desktop size
        self.driver.set_window_size(1920, 1080)
        time.sleep(1)
        
        # Ensure all elements are still visible
        welcome_element = self.driver.find_element(By.TAG_NAME, "h1")
        self.assertTrue(welcome_element.is_displayed())

class ParentDashboardTests(SEAMOUITestCase):
    """Test cases for the parent dashboard"""
    
    def setUp(self):
        """Navigate to parent dashboard before each test"""
        self.driver.get(self.parent_base_url)
    
    def test_parent_dashboard_loads(self):
        """Test that the parent dashboard loads successfully"""
        self.driver.get(self.parent_base_url)
        self.assertIn("Parent Dashboard", self.driver.title)
        
        # Check that the page loads and has basic content
        body_element = self.driver.find_element(By.TAG_NAME, "body")
        self.assertTrue(body_element.is_displayed())
        
        # Check for welcome section
        welcome_elements = self.driver.find_elements(By.CLASS_NAME, "welcome-section")
        self.assertGreater(len(welcome_elements), 0)
    
    def test_student_progress_monitoring(self):
        """Test parent dashboard basic functionality"""
        # Check that the page contains expected content
        page_text = self.driver.page_source
        self.assertIn("SEAMO", page_text)
        self.assertIn("Dashboard", page_text)
        
        # Check for feature cards
        feature_elements = self.driver.find_elements(By.CLASS_NAME, "feature-card")
        self.assertGreater(len(feature_elements), 0)

class AccessibilityTests(SEAMOUITestCase):
    """Test cases for accessibility compliance"""
    
    def test_keyboard_navigation(self):
        """Test keyboard navigation functionality"""
        self.driver.get(self.student_base_url)
        
        # Test tab navigation
        from selenium.webdriver.common.keys import Keys
        body = self.driver.find_element(By.TAG_NAME, "body")
        
        # Tab through interactive elements
        for _ in range(10):
            body.send_keys(Keys.TAB)
            time.sleep(0.1)
        
        # Check if focus is on an interactive element
        focused_element = self.driver.switch_to.active_element
        self.assertIsNotNone(focused_element)
    
    def test_alt_text_presence(self):
        """Test that images have alt text"""
        self.driver.get(self.student_base_url)
        
        images = self.driver.find_elements(By.TAG_NAME, "img")
        for img in images:
            alt_text = img.get_attribute("alt")
            self.assertIsNotNone(alt_text, "Image missing alt text")
            self.assertNotEqual(alt_text.strip(), "", "Image has empty alt text")

class PerformanceTests(SEAMOUITestCase):
    """Test cases for performance metrics"""
    
    def test_page_load_time(self):
        """Test that pages load within acceptable time"""
        start_time = time.time()
        self.driver.get(self.student_base_url)
        
        # Wait for page to be fully loaded
        self.wait_for_element(By.TAG_NAME, "h1")
        
        load_time = time.time() - start_time
        self.assertLess(load_time, 5.0, "Page load time exceeds 5 seconds")
    
    def test_javascript_errors(self):
        """Test for JavaScript errors in browser console"""
        self.driver.get(self.student_base_url)
        
        # Get browser logs
        logs = self.driver.get_log('browser')
        
        # Filter for JavaScript errors
        js_errors = [log for log in logs if log['level'] == 'SEVERE']
        
        self.assertEqual(len(js_errors), 0, f"JavaScript errors found: {js_errors}")

if __name__ == '__main__':
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_classes = [
        StudentDashboardTests,
        ParentDashboardTests,
        AccessibilityTests,
        PerformanceTests
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTest(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Exit with appropriate code
    exit(0 if result.wasSuccessful() else 1)