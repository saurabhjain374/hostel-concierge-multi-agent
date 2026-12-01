# Design Note – Hostel Concierge Multi-Agent System

## 1. What does this project do?

This project is a simple AI concierge for Sunrise Hostel. A guest can ask about their booking, checkout, kitchen hours, menu and food orders.

The system has one main agent called the **Orchestrator** and two specialist agents:

- **Booking Specialist** – handles booking details and checkout requests.
- **Kitchen Specialist** – handles kitchen status, menu details and food orders.

The project uses Python, LangGraph, LangChain, Ollama and MCP. It uses sample data stored in JSON files. It is an assignment prototype, not a live hotel system.

## 2. Why use an Orchestrator with two specialists instead of one agent?

The Orchestrator is the only agent that talks to the guest. It understands the request and sends each part to the correct specialist.

I separated Booking and Kitchen because they have different responsibilities and different tools. This keeps each agent focused and limits what it can access.

For example:

- A question about a room or checkout goes to the Booking Specialist.
- A question about food or the menu goes to the Kitchen Specialist.
- A request about checkout and breakfast can go to both specialists.

### Where does delegation happen in the code?

The delegation is handled in **src/orchestrator/orchestrator.py**, inside the **HostelOrchestrator.ainvoke()** method.

The method checks the guest's message for booking and kitchen keywords:

- When it finds a booking request, it calls **self.booking_agent.ainvoke(...)**.
- When it finds a kitchen request, it calls **self.kitchen_agent.ainvoke(...)**.

These are separate checks, so one guest message can call both specialists. Each specialist receives instructions for only its part of the request.

The specialist agents and their tools are set up in **src/agents/specialists.py**. The Orchestrator receives the two agents and calls them when needed.

### Would one agent have been enough?

Yes. For a small project, one agent with all four tools could handle these requests.

I chose three agents because the assignment is about multi-agent coordination, and the two areas have separate responsibilities. This design also gives each specialist only the tools it needs. It is easier to test and maintain, and it reduces the chance of one specialist using a tool meant for the other.

The extra Orchestrator and specialist setup adds some complexity. For this assignment, the clearer separation and safer tool access make that trade-off worthwhile.

## 3. How are approval and tool access enforced in code? Why is a system prompt not enough?

A system prompt tells an AI agent what it should do. It is useful for guidance, but it is not a security control. A model can misunderstand an instruction or choose the wrong action. Important rules must therefore be checked by application code.

### Approval is checked by application code

Checkout and food-order tools do not complete these actions immediately. They return a request with the status **pending_approval**.

The Orchestrator stores that request using **ApprovalManager** in **src/approval/__init__.py**. It then asks the guest to reply with **APPROVE** or **REJECT**.

When the guest replies, the Orchestrator checks the pending request and calls the approval manager. The approval manager checks that:

- The request exists.
- The guest making the decision owns the request.
- The request is still pending and has not already been decided.

If approved, the demo marks the workflow as simulated complete. If rejected, the action is cancelled and is not executed.

The approval manager keeps its data in memory. Approval information is not saved after the application stops. The demo also does not physically check out a guest or prepare and deliver food.

### Tool access is limited in code

The tool access rules are set in **src/agents/specialists.py**, in **create_specialist_toolsets()**.

- Booking receives only **get_my_booking** and **request_my_checkout**.
- Kitchen receives only **get_kitchen_menu** and **request_my_food_order**.

Each specialist is created with its own tool list. A specialist cannot call a tool that was not given to it.

The application also supplies the authenticated guest ID to the tool wrappers. The guest and the AI model do not choose the guest ID. This helps stop one guest from reading another guest's booking.

Each specialist has its own limit of four MCP tool executions per invocation. The Orchestrator also sets a LangGraph recursion limit of 12 for each specialist call.

These rules are enforced by code, not only by prompt instructions.

## 4. How did I test each hard case?

I created separate test modules for the main risks and edge cases. The table below shows the important cases and where they are tested.

| Hard case | How it is tested |
|---|---|
| Booking and Kitchen must not share tools | **test_specialists.py** and **test_tool_call_limit.py** check the exact tool lists and confirm that they do not overlap. |
| A specialist must not exceed its tool-call limit | **test_tool_call_limit.py** makes four calls, checks that the fifth is blocked, and checks that the two specialists have separate counters. |
| A new specialist invocation can use its own limit again | **test_tool_call_limit.py** checks that the counter resets for a new invocation. |
| A guest must not access another guest's booking | **test_guest_isolation.py** checks that the application supplies the guest ID and that the guest cannot pass a different ID to the tool. **test_r6_cross_room.py** checks the room 204 scenario. |
| A guest must not approve another guest's request | **test_approval.py** checks that a different guest cannot approve the request and that it remains pending. |
| A request cannot be approved or rejected twice | **test_approval.py** checks that a second decision is rejected. |
| Unknown approval requests must not be accepted | **test_approval.py** checks that a request ID that does not exist returns an error. |
| Checkout and food orders need approval | **test_checkout_approval.py** and **test_food_order_approval.py** check the approval flow. |
| Rejected requests must not be completed | **test_checkout_rejection.py** and **test_approval.py** check that rejection cancels the request. |
| Guests with an invalid booking status must not perform restricted actions | **test_checked_out_guest.py** and **test_not_arrived_guest.py** check these cases. |
| Follow-up messages must use earlier conversation context | **test_conversation_memory.py**, **test_contextual_followup.py** and **test_r4_kitchen_memory.py** check conversation history and follow-up questions. |
| One request can need both specialists | **test_r5_combined_request.py** checks a request that needs Booking and Kitchen information. |
| Unclear or unsupported requests must be handled safely | **test_ambiguous_requests.py**, **test_out_of_scope.py** and **test_r7_out_of_scope.py** check these cases. |
| MCP tools must be discovered and called | **test_mcp_client.py** and **test_mcp_tools.py** check MCP client and tool behaviour. |

### Test results

I ran all 22 test modules individually. All 22 passed.

I also ran **python -m pytest -q**.

Result: **5 passed**.

There were no failed tests in these runs.

## 5. Known limitations

- The project uses sample guest, menu and kitchen data stored in JSON files.
- Approval requests are kept in memory and are lost when the application stops.
- Approval completion is simulated. There is no live hotel checkout or food delivery.
- The project is demonstrated through test and demo modules. It does not include a guest-facing web application.

## 6. Main code files

- **src/orchestrator/orchestrator.py** – receives guest messages, routes requests to specialists and handles approval responses.
- **src/agents/specialists.py** – creates the Booking and Kitchen agents, their separate tools and their tool-call limits.
- **src/approval/__init__.py** – creates and tracks approval requests and checks guest decisions.
- **src/mcp_server/server.py** – provides the MCP tools and applies business checks.
- **tests/** – contains the test modules.
- **traces/** – contains the saved outputs for the assignment scenarios.
