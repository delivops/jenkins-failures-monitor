#!/usr/bin/env python3
"""
Configuration settings for Jenkins failure threshold monitor.
"""

import os

# Jenkins Configuration
JENKINS_URL = os.getenv('JENKINS_URL')
JENKINS_USER = os.getenv('JENKINS_USER')
JENKINS_TOKEN = os.getenv('JENKINS_TOKEN')

# Slack Configuration
SLACK_BOT_TOKEN = os.getenv('SLACK_BOT_TOKEN')
SLACK_CHANNEL = os.getenv('SLACK_CHANNEL', '#jenkins-health')

# Monitoring Configuration
PERIOD_HOURS = int(os.getenv('PERIOD_HOURS', 1))  # Time period to look back
FAILURE_THRESHOLD = int(os.getenv('FAILURE_THRESHOLD', 15))  # Number of failures to trigger alert
