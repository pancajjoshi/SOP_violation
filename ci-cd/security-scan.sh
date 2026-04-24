#!/bin/bash

# Security scanning script for CI/CD pipeline
# This script runs security scans and reports vulnerabilities

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
echo_color() {
  echo -e "$1$2${NC}"
}

# Function to check if command exists
command_exists() {
  command -v "$1" >/dev/null 2>&1
}

# Check if required tools are installed
echo_color $YELLOW "[INFO] Checking for required tools..."

if ! command_exists bandit; then
  echo_color $RED "[ERROR] bandit is not installed. Please install it with: pip install bandit"
  exit 1
fi

if ! command_exists safety; then
  echo_color $RED "[ERROR] safety is not installed. Please install it with: pip install safety"
  exit 1
fi

if ! command_exists trivy; then
  echo_color $RED "[ERROR] trivy is not installed. Please install it from: https://aquasecurity.github.io/trivy/"
  exit 1
fi

# Run Python security checks with bandit
echo_color $YELLOW "[INFO] Running Python security checks with bandit..."
bandit -r . -f json -o bandit-report.json || echo_color $YELLOW "[WARN] Bandit found issues or failed to run"

# Check for known vulnerabilities in dependencies with safety
echo_color $YELLOW "[INFO] Checking for known vulnerabilities in dependencies with safety..."
safety check --full-report || echo_color $YELLOW "[WARN] Safety found vulnerable dependencies"

# Scan Docker images with Trivy (if Dockerfile exists)
if [ -f "Dockerfile" ]; then
  echo_color $YELLOW "[INFO] Scanning Docker image with Trivy..."
  trivy fs --security-checks vuln,config . || echo_color $YELLOW "[WARN] Trivy found issues"
fi

# If we have a requirements.txt, scan it specifically
if [ -f "requirements.txt" ]; then
  echo_color $YELLOW "[INFO] Scanning requirements.txt with safety..."
  safety check -r requirements.txt --full-report || echo_color $YELLOW "[WARN] Safety found vulnerable dependencies in requirements.txt"
fi

# Report summary
echo_color $GREEN "[SUCCESS] Security scanning completed."

# Show any generated reports
if [ -f "bandit-report.json" ]; then
  echo_color $YELLOW "[INFO] Bandit report generated: bandit-report.json"
  # Show high severity issues if any
  HIGH_ISSUES=$(jq -r '.results[] | select(.issue_severity=="HIGH") | .filename + ":" + (.line_range | tostring) + " - " + .issue_text' bandit-report.json 2>/dev/null || echo "None")
  if [ "$HIGH_ISSUES" != "None" ] && [ -n "$HIGH_ISSUES" ]; then
    echo_color $RED "[HIGH SEVERITY ISSUES FOUND]:"
    echo "$HIGH_ISSUES"
  fi
fi

echo_color $GREEN "[INFO] Security scan finished. Please review any warnings or reports above."
