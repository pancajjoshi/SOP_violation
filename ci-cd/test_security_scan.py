import unittest
import os
import subprocess
import tempfile
import json

class TestSecurityScan(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory for testing
        self.test_dir = tempfile.TemporaryDirectory()
        self.original_cwd = os.getcwd()
        os.chdir(self.test_dir.name)
        
        # Create a simple Python file with a security issue for testing
        with open('vulnerable.py', 'w') as f:
            f.write('''
import subprocess
user_input = "echo hello"
subprocess.call(user_input, shell=True)  # Security issue
''')
        
        # Create a requirements.txt with a known vulnerable package
        with open('requirements.txt', 'w') as f:
            f.write('django==1.11.0\n')  # Old version with known vulnerabilities
    
    def tearDown(self):
        os.chdir(self.original_cwd)
        self.test_dir.cleanup()
    
    def test_security_scan_script_exists(self):
        """Test that the security scan script exists"""
        script_path = os.path.join(self.original_cwd, 'ci-cd', 'security-scan.sh')
        self.assertTrue(os.path.exists(script_path), "Security scan script should exist")
    
    def test_security_scan_script_executable(self):
        """Test that the security scan script is executable"""
        script_path = os.path.join(self.original_cwd, 'ci-cd', 'security-scan.sh')
        self.assertTrue(os.access(script_path, os.X_OK), "Security scan script should be executable")
    
    def test_bandit_installed(self):
        """Test that bandit is installed and available"""
        try:
            result = subprocess.run(['bandit', '--version'], 
                                  capture_output=True, text=True, check=True)
            self.assertIn('bandit', result.stdout.lower())
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.fail("Bandit should be installed and available in PATH")
    
    def test_safety_installed(self):
        """Test that safety is installed and available"""
        try:
            result = subprocess.run(['safety', '--version'], 
                                  capture_output=True, text=True, check=True)
            self.assertIn('safety', result.stdout.lower())
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.fail("Safety should be installed and available in PATH")
    
    def test_security_scan_execution(self):
        """Test that the security scan script can execute without errors"""
        script_path = os.path.join(self.original_cwd, 'ci-cd', 'security-scan.sh')
        
        # Copy the script to our test directory
        import shutil
        shutil.copy(script_path, '.')
        
        # Make it executable
        os.chmod('security-scan.sh', 0o755)
        
        # Run the script
        try:
            result = subprocess.run(['./security-scan.sh'], 
                                  capture_output=True, text=True, timeout=120)
            # Script should complete without error exit code
            # Note: We expect warnings but not failure
            self.assertIn("Security scanning completed", result.stdout)
        except subprocess.TimeoutExpired:
            self.fail("Security scan script timed out")
        except subprocess.CalledProcessError as e:
            # If it fails, it should be due to missing tools, not script errors
            self.assertIn("Checking for required tools", e.stdout)
