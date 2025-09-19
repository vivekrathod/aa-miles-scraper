import asyncio
import os
import shutil
from browser_use import Agent, ChatAzureOpenAI, Browser

async def main():
    # Create the language model interface
    llm = ChatAzureOpenAI(model="gpt-5-mini")

    # macOS Chrome setup with your Vivek profile (Default)
    chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

    # Use a separate automation directory to avoid conflicts with regular Chrome
    automation_dir = os.path.expanduser("~/Library/Application Support/Chrome-Automation")
    os.makedirs(automation_dir, exist_ok=True)

    # Copy profile data if it doesn't exist in automation directory
    source_profile = os.path.expanduser("~/Library/Application Support/Google/Chrome/Default")
    target_profile = os.path.join(automation_dir, "Default")

    if not os.path.exists(target_profile) and os.path.exists(source_profile):
        print(f"📂 Copying profile data from {source_profile} to {target_profile}")
        shutil.copytree(source_profile, target_profile)

    # Create browser with your Default profile (which contains your saved AA login)
    browser = Browser(
        executable_path=chrome_path,
        user_data_dir=automation_dir,
        profile_directory="Default",
        headless=False
    )

    # Define the browser agent with the LLM
    agent = Agent(
        task='Visit https://duckduckgo.com and search for "browser-use founders"',
        llm = llm,
        browser=browser,
    )

    # Ask the agent to perform a task
    result = await agent.run()
    await browser.close()

    # Print the result
    print(result)

# Run the async main function
if __name__ == '__main__':
    asyncio.run(main())