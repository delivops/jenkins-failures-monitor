#!/usr/bin/env python3
"""
Jenkins failure threshold monitor.
Monitors Jenkins jobs and sends alerts when failure thresholds are exceeded.
"""

import sys
from jenkins_client import JenkinsClient
from slack_notifier import SlackNotifier
import config


def main():
    """Main entry point for the Jenkins failure threshold monitor."""
    print(f"� Starting Jenkins failure monitoring...")
    print(f"   Period: {config.PERIOD_HOURS} hour(s)")
    print(f"   Threshold: {config.FAILURE_THRESHOLD} failures")
    print(f"   Jenkins: {config.JENKINS_URL}")
    print(f"   Slack Channel: {config.SLACK_CHANNEL}")
    
    try:
        # Initialize Jenkins client
        jenkins = JenkinsClient()
        
        # Get failure summary for all jobs
        print(f"� Collecting failure data for the last {config.PERIOD_HOURS} hour(s)...")
        job_failures = jenkins.get_failure_summary()
        
        if not job_failures:
            print("✅ No job failures found in the specified period.")
            return
            
        print(f"� Found failures in {len(job_failures)} job(s):")
        for job_name, count in sorted(job_failures.items(), key=lambda x: x[1], reverse=True):
            status = "🚨 THRESHOLD EXCEEDED" if count >= config.FAILURE_THRESHOLD else "✅ Within threshold"
            print(f"   {job_name}: {count} failures - {status}")
        
        # Send Slack notification if any jobs exceeded threshold
        notifier = SlackNotifier()
        notifier.send_threshold_alert(job_failures)
        
    except Exception as e:
        print(f"❌ Error running failure monitor: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
