"""
Quick start script for NBA Analytics System
Run this to start both API and Dashboard
"""
import subprocess
import sys
import time
import os

def start_api():
    """Start the Flask API server"""
    print("Starting API server...")
    api_script = os.path.join('src', 'api', 'enhanced_api.py')
    if not os.path.exists(api_script):
        api_script = 'api.py'  # Fallback to basic API
    
    return subprocess.Popen([sys.executable, api_script])

def start_dashboard():
    """Start the Dash dashboard"""
    print("Starting Dashboard...")
    time.sleep(2)  # Wait for API to start
    return subprocess.Popen([sys.executable, 'app.py'])

if __name__ == '__main__':
    print("="*50)
    print("NBA Real-Time Analytics System")
    print("="*50)
    print("\nStarting services...")
    
    # Start API
    api_process = start_api()
    
    # Start Dashboard
    dashboard_process = start_dashboard()
    
    print("\n" + "="*50)
    print("Services started!")
    print("="*50)
    print(f"API: http://localhost:5000")
    print(f"Dashboard: http://localhost:8050")
    print("\nPress Ctrl+C to stop all services")
    print("="*50)
    
    try:
        # Wait for both processes
        api_process.wait()
        dashboard_process.wait()
    except KeyboardInterrupt:
        print("\n\nStopping services...")
        api_process.terminate()
        dashboard_process.terminate()
        print("Services stopped.")

