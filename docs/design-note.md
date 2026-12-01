# Design Note – Hostel Concierge Multi-Agent System

## Project overview

This project is an AI concierge for Sunrise Hostel. Guests can ask about their booking, checkout, kitchen hours, menu and food orders. It uses Python, LangGraph, LangChain, Ollama and MCP, with sample data stored in JSON files.

The system has one guest-facing **Orchestrator** and two specialist agents:
- **Booking Specialist:** booking details and checkout requests.
- **Kitchen Specialist:** kitchen status, menu details and food orders.

## 1. Why an Orchestrator with two specialists instead of one agent?

The Orchestrator is the only agent that talks to the guest. It understands the request and sends each part to the right specialist. Booking and Kitchen have different responsibilities and different tools, so keeping them separate makes the system easier to understand, test and maintain.

**Where does delegation happen?** It happens in **src/orchestrator/orchestrator.py**, inside **HostelOrchestrator.ainvoke()**. The method checks the guest's message for booking and kitchen requests. It calls **self.booking_agent.ainvoke(...)** for booking work and **self.kitchen_agent.ainvoke(...)** for kitchen work. These are separate checks, so one request can call both specialists. The specialist agents and their tools are created in **src/agents/specialists.py**.

**Would one agent have been enough?** Yes. One agent with all four tools could handle this small set of requests. I chose separate specialists because each one gets only the tools it needs. This gives clearer responsibilities and reduces the chance of a Booking agent using a Kitchen tool, or the other way around. It adds some setup, but the separation is useful for this assignment.

## 2. How are approval and tool access enforced in code? Why is a system prompt not enough?

A system prompt gives the AI instructions, but it is not a security control. A model can misunderstand or ignore an instruction. Important rules must be checked by application code.

**Approval:** Checkout and food-order tools return a request with the status **pending_approval** instead of completing the action. The Orchestrator stores it using **ApprovalManager** in **src/approval/__init__.py** and asks the guest to reply **APPROVE** or **REJECT**. The approval manager checks that the request exists, belongs to the guest making the decision and is still pending. It prevents another guest from deciding the request and prevents a second decision. Rejection cancels the request. Approval marks the demo workflow as simulated complete; it does not physically check out a guest or prepare food.

**Tool access:** **create_specialist_toolsets()** in **src/agents/specialists.py** creates separate tool lists:
- Booking: **get_my_booking**, **request_my_checkout**.
- Kitchen: **get_kitchen_menu**, **request_my_food_order**.

Each specialist is created with only its own tools. The application also supplies the authenticated guest ID to the tool wrappers, so the guest and model cannot choose another guest ID. Each specialist can make up to four MCP tool executions per invocation. The Orchestrator also sets a LangGraph recursion limit of 12 for each specialist call.

## 3. How did I test each hard case?

I created tests for the main risks and edge cases:

| Hard case | Test modules |
|---|---|
| Booking and Kitchen must have separate tools | **test_specialists.py**, **test_tool_call_limit.py** |
| The fifth tool call is blocked, counters are separate and reset for a new invocation | **test_tool_call_limit.py** |
| A guest cannot access another guest's booking or room | **test_guest_isolation.py**, **test_r6_cross_room.py** |
| A guest cannot approve another guest's request; unknown and duplicate decisions are rejected | **test_approval.py** |
| Checkout and food orders need approval; rejection does not complete the action | **test_checkout_approval.py**, **test_checkout_rejection.py**, **test_food_order_approval.py**, **test_approval.py** |
| Checked-out and not-yet-arrived guests cannot make restricted requests | **test_checked_out_guest.py**, **test_not_arrived_guest.py** |
| Conversation history and follow-up questions work | **test_conversation_memory.py**, **test_contextual_followup.py**, **test_r4_kitchen_memory.py** |
| One request can need both specialists | **test_r5_combined_request.py** |
| Unclear and unsupported requests are handled safely | **test_ambiguous_requests.py**, **test_out_of_scope.py**, **test_r7_out_of_scope.py** |
| MCP client, tools and sample data work | **test_mcp_client.py**, **test_mcp_tools.py**, **test_mock_data.py** |

**Test results:** All 22 test modules passed when run individually. The command **python -m pytest -q** also passed with **5 tests passed**. There were no failed tests.

## Known limitations

The project uses sample JSON data. Approval information is kept in memory and is lost when the application stops. Checkout and food-order completion are simulated. The project has no live hotel connection or guest-facing web application.
