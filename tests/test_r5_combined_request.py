
import asyncio

from src.orchestrator.orchestrator import create_hostel_orchestrator


async def main():
    orchestrator = await create_hostel_orchestrator(
        guest_id="G001"
    )

    question = (
        "I check out at 7 am tomorrow, "
        "can I get breakfast ready?"
    )

    print(f"\nGUEST: {question}")

    result = await orchestrator.ainvoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    print("\n========== EXECUTION TRACE ==========")

    for index, message in enumerate(result["messages"], start=1):
        print(f"\nMESSAGE {index}")

        if isinstance(message, dict):
            print(f"CONTENT: {message.get('content', '')}")
        else:
            print(f"CONTENT: {message.content}")

    print("\n========== FINAL RESPONSE ==========")
    print(result["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
