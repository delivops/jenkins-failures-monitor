#!/usr/bin/env python3
"""
Slack notification module for sending Jenkins failure threshold alerts.
"""

import requests
from typing import Dict
import config


class SlackNotifier:
    """Handles Slack notifications for Jenkins failure threshold alerts."""
    
    def __init__(self):
        self.bot_token = config.SLACK_BOT_TOKEN
        self.channel = config.SLACK_CHANNEL
    
    def send_threshold_alert(self, job_failures: Dict[str, int]) -> bool:
        """Send alert for jobs that exceeded the failure threshold."""
        if not self.bot_token or not self.channel:
            print("❌ Slack credentials not configured. Cannot send notifications.")
            return False
            
        # Filter jobs that exceed threshold
        threshold_exceeded = {
            job: count for job, count in job_failures.items() 
            if count >= config.FAILURE_THRESHOLD
        }
        
        if not threshold_exceeded:
            print(f"✅ No jobs exceeded the threshold of {config.FAILURE_THRESHOLD} failures in the last {config.PERIOD_HOURS} hour(s)")
            return True
            
        # Build message for jobs that exceeded threshold
        message = self._build_alert_message(threshold_exceeded)
        
        # Send to Slack
        return self._send_message(message)
    
    def _build_alert_message(self, job_failures: Dict[str, int]) -> str:
        """Build the alert message for Slack."""
        total_jobs = len(job_failures)
        total_failures = sum(job_failures.values())
        
        message_parts = [
            f"🚨 *Jenkins Failure Threshold Alert*",
            f"",
            f"*{total_jobs} job(s)* exceeded the failure threshold of *{config.FAILURE_THRESHOLD}* in the last *{config.PERIOD_HOURS} hour(s)*",
            f"Total failures: *{total_failures}*",
            f"",
            f"*Job Failure Counts:*"
        ]
        
        # Sort jobs by failure count (highest first)
        sorted_jobs = sorted(job_failures.items(), key=lambda x: x[1], reverse=True)
        
        for job_name, failure_count in sorted_jobs:
            jenkins_job_url = f"{config.JENKINS_URL}/job/{job_name}"
            message_parts.append(f"• <{jenkins_job_url}|{job_name}>: {failure_count} failures")
        
        return "\n".join(message_parts)
    
    def _send_message(self, text: str) -> bool:
        """Send message to Slack."""
        url = "https://slack.com/api/chat.postMessage"
        headers = {
            "Authorization": f"Bearer {self.bot_token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "channel": self.channel,
            "text": text,
            "mrkdwn": True
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            if result.get("ok"):
                print("✅ Slack alert sent successfully!")
                return True
            else:
                error = result.get("error", "Unknown error")
                print(f"❌ Slack API error: {error}")
                return False
                
        except requests.RequestException as e:
            print(f"❌ Failed to send Slack message: {e}")
            return False

