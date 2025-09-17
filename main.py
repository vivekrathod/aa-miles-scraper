import asyncio
from browser_use import Agent, ChatAzureOpenAI

async def main():
    # Create the language model interface
    llm = ChatAzureOpenAI(model="gpt-5-mini")

    # Define the browser agent with the LLM
    agent = Agent(
        task = "Search for the latest Python release on DuckDuckGo.",
        llm = llm,
    )

    # Ask the agent to perform a task
    result = await agent.run()

    # Print the result
    print(result)

# Run the async main function
if __name__ == '__main__':
    asyncio.run(main())