#!/usr/bin/env python3
"""
Jenkins client for failure threshold monitoring.
"""

import requests
from datetime import datetime, timedelta
from typing import Dict, List
import config


class JenkinsClient:
    def __init__(self):
        self.base_url = config.JENKINS_URL.rstrip('/')
        self.auth = (config.JENKINS_USER, config.JENKINS_TOKEN)
        
    def get_all_jobs(self) -> List[str]:
        """Get list of all job names, including jobs in folders."""
        print("🔍 Fetching all Jenkins jobs...")
        jobs = self._get_jobs_recursive(self.base_url)
        print(f"📊 Found {len(jobs)} total jobs")
        return jobs
    
    def _get_jobs_recursive(self, base_url: str) -> List[str]:
        """Recursively get jobs from a path, including jobs inside folders."""
        url = f"{base_url}/api/json?tree=jobs[name,_class]"
        response = requests.get(url, auth=self.auth)
        response.raise_for_status()
        
        jobs_data = response.json()
        job_names = []
        
        for job in jobs_data.get('jobs', []):
            job_name = job['name']
            job_class = job.get('_class', '')
            
            # Check if this is a folder
            if 'folder' in job_class.lower():
                # Recursively get jobs from this folder
                folder_url = f"{base_url}/job/{requests.utils.quote(job_name, safe='')}"
                nested_jobs = self._get_jobs_recursive(folder_url)
                # Prefix nested jobs with folder path
                job_names.extend([f"{job_name}/{nested}" for nested in nested_jobs])
            else:
                job_names.append(job_name)
        
        return job_names
    
    def _job_path(self, job_name: str) -> str:
        """Convert job name (with slashes for folders) to Jenkins URL path."""
        parts = job_name.split('/')
        return '/job/'.join(requests.utils.quote(p, safe='') for p in parts)
    
    def get_job_failures_count(self, job_name: str, since: datetime) -> int:
        """Get count of failed builds for a job since the given time."""
        since_timestamp = int(since.timestamp() * 1000)  # Convert to milliseconds
        
        # Get builds from the job
        url = f"{self.base_url}/job/{self._job_path(job_name)}/api/json?tree=builds[number,timestamp,result]"
        try:
            response = requests.get(url, auth=self.auth)
            response.raise_for_status()
            
            builds_data = response.json()
            
            # Check if 'builds' key exists
            if 'builds' not in builds_data:
                print(f"⚠️  Job {job_name}: No 'builds' key in response. Keys: {list(builds_data.keys())}")
                return 0
                
            builds = builds_data['builds']
            if not builds:
                print(f"📝 Job {job_name}: No builds found")
                return 0
                
            failure_count = 0
            
            for build in builds:
                build_timestamp = build.get('timestamp', 0)
                if build_timestamp < since_timestamp:
                    break  # Builds are ordered by time, so we can stop here
                    
                if build.get('result') == 'FAILURE':
                    failure_count += 1
                    
            if failure_count > 0:
                print(f"🔴 Job {job_name}: {failure_count} failures found")
                    
            return failure_count
            
        except Exception as e:
            print(f"❌ Error fetching builds for job {job_name}: {e}")
            raise
    
    def get_failure_summary(self) -> Dict[str, int]:
        """Get failure count for all jobs in the configured period."""
        since = datetime.now() - timedelta(hours=config.PERIOD_HOURS)
        job_failures = {}
        
        jobs = self.get_all_jobs()
        print(f"🔄 Processing {len(jobs)} jobs for failure counts...")
        
        for i, job_name in enumerate(jobs, 1):
            try:
                print(f"📊 [{i}/{len(jobs)}] Checking job: {job_name}")
                failure_count = self.get_job_failures_count(job_name, since)
                if failure_count > 0:  # Only include jobs with failures
                    job_failures[job_name] = failure_count
            except requests.RequestException as e:
                print(f"❌ Request error for job {job_name}: {e}")
                continue
            except Exception as e:
                print(f"❌ Unexpected error for job {job_name}: {e}")
                continue
                
        print(f"✅ Completed processing. Found {len(job_failures)} jobs with failures")
        return job_failures
