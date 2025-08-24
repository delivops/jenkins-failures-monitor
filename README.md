# Jenkins Failure Threshold Monitor

A simple monitoring tool that tracks Jenkins job failures and sends Slack alerts when failure thresholds are exceeded.

## Features

- 📊 Monitors all Jenkins jobs for failures in a configurable time period
- 🚨 Sends Slack alerts when jobs exceed the configured failure threshold
- ⚡ Simple and lightweight - just counts failures, no log analysis
- 🔧 Easy configuration via environment variables

## How It Works

The monitor:
1. Fetches all Jenkins jobs
2. Counts failures for each job within the specified time period
3. Identifies jobs that exceed the failure threshold
4. Sends a Slack message summarizing jobs that exceeded the threshold

## Configuration

Set the following environment variables:

### Required
- `JENKINS_URL` - Your Jenkins server URL (e.g., `https://jenkins.example.com`)
- `JENKINS_USER` - Jenkins username
- `JENKINS_TOKEN` - Jenkins API token
- `SLACK_BOT_TOKEN` - Slack bot token
- `SLACK_CHANNEL` - Slack channel for notifications (e.g., `#jenkins-health`)

### Optional
- `PERIOD_HOURS` - Time period to look back for failures (default: 1 hour)
- `FAILURE_THRESHOLD` - Number of failures to trigger alert (default: 15)

## Installation

1. Clone this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

```bash
python main.py
```

## Example

With default settings (1 hour period, 15 failure threshold), the tool will:
- Look at the last 1 hour of Jenkins builds
- Send a Slack alert if any job has 15 or more failures in that hour
- The alert will list all jobs that exceeded the threshold with their failure counts

## Slack Message Format

When jobs exceed the threshold, you'll receive a message like:

```
� Jenkins Failure Threshold Alert

2 job(s) exceeded the failure threshold of 15 in the last 1 hour(s)
Total failures: 32

Job Failure Counts:
• my-flaky-job: 18 failures
• another-failing-job: 14 failures
```

## Docker Support

You can also run this using Docker:

```bash
docker build -t jenkins-failure-monitor .
docker run --env-file .env jenkins-failure-monitor
```

## License

This project is licensed under the MIT License - see the LICENSE file for details.
