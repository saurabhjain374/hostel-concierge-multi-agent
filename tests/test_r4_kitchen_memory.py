
import asyncio

from src.orchestrator.orchestrator import create_hostel_orchestrator


async def main():
    orchestrator = await create_hostel_orchestrator(
        guest_id="G001"
    )

    # Turn 1: Ask about kitchen status.
    first_question = "Is the kitchen open now?"

    print(f"\nGUEST: {first_question}")

    first_result = await orchestrator.ainvoke({
        "messages": [
            {"role": "user", "content": first_question}
        ]
    })

    conversation = first_result["messages"]

    print("\n========== TURN 1 RESPONSE ==========")
    print(conversation[-1].content)

    # Turn 2: Follow up without repeating the kitchen context.
    second_question = "And what's on the menu?"

    print(f"\nGUEST: {second_question}")

    second_result = await orchestrator.ainvoke({
        "messages": conversation + [
            {"role": "user", "content": second_question}
        ]
    })

    conversation = second_result["messages"]

    print("\n========== TURN 2 RESPONSE ==========")
    print(conversation[-1].content)

    print("\n========== CONVERSATION MEMORY VERIFICATION ==========")

    assert len(conversation) == 4, (
        "FAIL: Expected two user messages and two assistant responses."
    )

    assert conversation[0]["content"] == first_question
    assert conversation[2]["content"] == second_question

    print("PASS: First conversation turn preserved.")
    print("PASS: Follow-up question appended to conversation history.")
    print("PASS: Conversation history maintained across both turns.")

    print("\nR4 KITCHEN MEMORY TEST COMPLETED!")


if __name__ == "__main__":
    asyncio.run(main())
