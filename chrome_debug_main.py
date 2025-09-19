#!/usr/bin/env python3
import asyncio
import os
import subprocess
import time
import requests
import json
from browser_use import Agent, ChatAzureOpenAI, Browser

def start_chrome_debug_mode(profile="Default", port=9222):
    """Start Chrome with remote debugging enabled"""
    chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    # Use a separate automation directory to avoid conflicts
    automation_dir = os.path.expanduser("~/Library/Application Support/Chrome-Automation")

    # Create automation directory if it doesn't exist
    os.makedirs(automation_dir, exist_ok=True)

    # Copy profile data if it doesn't exist in automation directory
    source_profile = os.path.expanduser(f"~/Library/Application Support/Google/Chrome/{profile}")
    target_profile = os.path.join(automation_dir, profile)

    if not os.path.exists(target_profile) and os.path.exists(source_profile):
        print(f"📂 Copying profile data from {source_profile} to {target_profile}")
        import shutil
        shutil.copytree(source_profile, target_profile)

    cmd = [
        chrome_path,
        f"--remote-debugging-port={port}",
        f"--user-data-dir={automation_dir}",
        f"--profile-directory={profile}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-background-timer-throttling"
    ]
    
    print(f"🚀 Starting Chrome in debug mode on port {port}...")
    print(f"📂 User data dir: {automation_dir}")
    print(f"👤 Profile: {profile}")
    print("Command:", " ".join(cmd))
    
    # Start Chrome process
    process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    # Wait for Chrome to start and CDP to be available
    print("⏳ Waiting for Chrome DevTools Protocol to be ready...")
    
    for attempt in range(30):  # Try for 30 seconds
        try:
            response = requests.get(f"http://localhost:{port}/json/version", timeout=2)
            if response.status_code == 200:
                cdp_info = response.json()
                print("✅ Chrome DevTools Protocol is ready!")
                print(f"Browser: {cdp_info.get('Browser', 'Unknown')}")
                print(f"WebSocket URL: {cdp_info.get('webSocketDebuggerUrl', 'Not found')}")
                return f"http://localhost:{port}", process
        except requests.exceptions.RequestException:
            pass
        
        time.sleep(1)
        print(f"  Attempt {attempt + 1}/30...")
    
    # If we get here, Chrome didn't start properly
    process.terminate()
    raise RuntimeError("Failed to start Chrome with remote debugging")

async def main():
    # Step 1: Start Chrome in debug mode with your profile
    try:
        cdp_url, chrome_process = start_chrome_debug_mode(profile="Default", port=9222)
    except RuntimeError as e:
        print(f"❌ Error: {e}")
        return
    
    try:
        # Step 2: Create LLM
        llm = ChatAzureOpenAI(model="gpt-5-mini")
        
        # Step 3: Connect browser-use to existing Chrome instance
        print(f"🔗 Connecting browser-use to Chrome at {cdp_url}")
        browser = Browser(
            cdp_url=cdp_url,
            headless=False
        )
        
        # Step 4: Create agent with enhanced task
        agent = Agent(
            task="open the American Airlines website, navigate to the login page, check if credentials are saved/auto-filled, and if so, proceed to log in and check my AAdvantage miles balance. If credentials are not auto-filled, ask me for permission before proceeding.",
            llm=llm,
            browser=browser,
        )
        
        # Step 5: Run the automation
        print("🤖 Starting browser automation...")
        result = await agent.run()
        
        # Step 6: Close browser session (browser-use handles this automatically with CDP)
        # await browser.close()  # Not needed when using CDP URL
        
        # Print result
        print("📋 Result:")
        print(result)
        
    except Exception as e:
        print(f"❌ Error during automation: {e}")
    
    finally:
        # Clean up Chrome process
        print("🧹 Cleaning up Chrome process...")
        chrome_process.terminate()
        time.sleep(2)
        if chrome_process.poll() is None:
            chrome_process.kill()

if __name__ == '__main__':
    asyncio.run(main())