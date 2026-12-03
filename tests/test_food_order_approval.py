
import asyncio
from src.orchestrator.orchestrator import create_hostel_orchestrator


async def main():
    orchestrator = await create_hostel_orchestrator(guest_id="G001")

    conversation = [
        {
            "role": "user",
            "content": "I would like to order one Veg Sandwich."
        }
    ]

    print("\nSTEP 1: Guest requests food order")

    result = await orchestrator.ainvoke({"messages": conversation})
    conversation = result["messages"]

    print("\nORCHESTRATOR RESPONSE:")
    print(conversation[-1].content)

    request_id = orchestrator.pending_approval_request_id
    assert request_id is not None, "No pending food order approval request created."

    print("\nSTEP 2: Guest decision")

    while True:
        choice = input("\nDo you approve or reject the food order? (A/R): ").strip().upper()

        if choice in ("A", "R"):
            break

        print("Please enter A or R.")

    decision = "APPROVE" if choice == "A" else "REJECT"

    conversation.append({"role": "user", "content": decision})

    result = await orchestrator.ainvoke({"messages": conversation})
    conversation = result["messages"]

    print("\nFINAL ORCHESTRATOR RESPONSE:")
    print(conversation[-1].content)

    request = orchestrator.approval_manager.get_request(request_id)
    assert request is not None, "Food order approval request not found."

    if choice == "A":
        assert request["approval_status"] == "approved"
        assert request["execution_status"] == "simulated_completed"

        print("\nPASS: Food order request approved.")
        print("PASS: Simulated food order workflow completed.")

    else:
        assert request["approval_status"] == "rejected"
        assert request["execution_status"] == "cancelled"

        print("\nPASS: Food order request rejected.")
        print("PASS: No food order action executed.")

    print("\nR3 INTERACTIVE TEST COMPLETED!")


if __name__ == "__main__":
    asyncio.run(main())
