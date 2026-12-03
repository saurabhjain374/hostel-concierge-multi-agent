# Hostel Concierge – Multi-Agent AI System

## About the project

This project is an AI concierge for a sample hostel called Sunrise Hostel.

Guests can ask questions about:
- Their booking and room details.
- Checkout requests.
- Kitchen opening hours.
- Food menu, prices, stock and allergens.
- Food orders.

The system uses one guest-facing **Orchestrator** and two specialist agents: the Booking Specialist and the Kitchen Specialist.

This is an assignment prototype. It uses sample data and simulated actions. It is not connected to a real hostel.

## 1. How the system works

The Orchestrator is the only agent that talks to the guest. It checks the request and sends it to the right specialist.

- **Booking Specialist:** booking details and checkout requests.
- **Kitchen Specialist:** kitchen status, menu details and food orders.

If a request needs both Booking and Kitchen information, the Orchestrator can call both specialists in the same conversation.

The specialists use MCP tools to read data and submit requests. The MCP server reads sample data from JSON files.

```text
                         Guest
                           |
                           v
                     Orchestrator
                    /             \
                   v               v
          Booking Specialist   Kitchen Specialist
                   |               |
             Booking tools     Kitchen tools
                   \               /
                    v             v
                       MCP Server
                           |
                           v
                    Sample JSON data
```

### Tools available to each specialist

| Specialist | Tools |
|---|---|
| Booking | get_my_booking, request_my_checkout |
| Kitchen | get_kitchen_menu, request_my_food_order |

Each specialist gets only its own tools. The application also supplies the guest ID, so the guest does not choose which guest record to access.

## 2. Main features

- Show the current guest's booking and checkout details.
- Show the menu, prices, stock, allergens and kitchen status.
- Handle a request that needs both specialists.
- Ask the guest to approve or reject checkout and food-order requests.
- Keep short-term conversation history for follow-up questions.
- Ask for more details when a request is unclear.
- Decline requests that are outside the hostel services.
- Keep Booking and Kitchen tool access separate.
- Limit tool calls and agent execution to help prevent repeated calls.

## 3. Approval and safety

### Guest approval

Checkout and food-order requests are not completed straight away.

1. The specialist checks the request.
2. The system creates a pending approval request.
3. The guest explicitly chooses **A** (approve) or **R** (reject) in the interactive test scripts. The Orchestrator processes the corresponding **APPROVE** or **REJECT** decision.
4. The approval manager checks the guest and request before recording the decision.

A rejected request is cancelled. The system does not mark it as completed. An approved request is marked as **simulated_completed**.

Approval data is stored in application memory. If the application stops, pending approval data is lost.

**Important:** Approval only completes a simulated workflow. It does not physically check out a guest, prepare food or deliver an order.

### Guest and tool access

- The application supplies the authenticated guest ID to the tool wrappers.
- The guest cannot enter a different guest ID as a tool argument.
- Booking and Kitchen receive separate tool lists.
- Each specialist can make up to four MCP tool executions per invocation.
- LangGraph recursion limits provide another check against an agent getting stuck in a loop.

These checks are handled by application code, not only by instructions in the AI prompt.

## 4. Sample data

The project uses these JSON files:

| File | What it contains |
|---|---|
| data/guests.json | Guest names, IDs, room numbers, booking dates and booking status |
| data/menu.json | Food and drink items, prices, stock and allergen details |
| data/kitchen_hours.json | Kitchen opening days, times and timezone |

The sample data includes guests with different booking statuses, an out-of-stock menu item and an item with a peanut allergen. Booking dates are test data and can be changed in `data/guests.json`; update related expected outputs in `traces/` when dates change.

## 5. Technology used

| Technology | Why it is used |
|---|---|
| Python 3.12 | Main programming language |
| LangGraph | Runs the agents and controls their execution |
| LangChain | Connects the language model and tools |
| Ollama | Runs the language model locally |
| llama3.2:3b | Chat model used by the agents |
| MCP Python SDK | Creates the MCP server and tools |
| langchain-mcp-adapters | Connects the agents to MCP tools |
| JSON | Stores the sample hostel data |
| pytest | Runs automated tests |

## 6. Requirements

Install the following before running the project:

- Python 3.12
- Ollama
- Git

Download the chat model:

```powershell
ollama pull llama3.2:3b
```

The project currently uses llama3.2:3b. It does not use an embedding model in its agent workflow.

## 7. Setup

Clone the repository:

```powershell
git clone https://github.com/saurabhjain374/hostel-concierge-multi-agent.git
cd hostel-concierge-multi-agent
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the required packages:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Check that Ollama is running and the model is available:

```powershell
ollama list
```

## 8. Run demo scenarios

The project provides test and demo modules. It does not currently have a separate web application or command-line chat application.

Run the main Orchestrator scenario:

```powershell
python -m tests.test_orchestrator
```

Run the interactive checkout approval/rejection scenario:

```powershell
python -m tests.test_checkout_approval
```

Run the interactive food-order approval/rejection scenario:

```powershell
python -m tests.test_food_order_approval
```

For each interactive approval test, enter:
- **A** to approve and verify the simulated completion.
- **R** to reject and verify that the request is cancelled without execution.

The MCP server starts automatically when the MCP client connects to it.

## 9. Test scenarios

Run an individual scenario with:

```powershell
python -m tests.<module_name>
```

The current scenario modules cover:

| Test module | What it checks |
|---|---|
| test_ambiguous_requests | The system asks questions when a request is unclear. |
| test_approval | Approval, rejection, guest ownership and duplicate decisions. |
| test_checked_out_guest | A checked-out guest cannot make restricted requests. |
| test_checkout_approval | Interactive checkout approval and rejection using A/R. |
| test_contextual_followup | The system understands references from earlier messages. |
| test_conversation_memory | Conversation history is kept between turns. |
| test_execution_limits | Specialist limits and routing boundaries. |
| test_food_order_approval | Interactive food-order approval and rejection using A/R. |
| test_guest_isolation | The application supplies the guest ID and protects guest data. |
| test_mcp_client | MCP client setup and tool discovery. |
| test_mcp_tools | MCP tool checks and business rules. |
| test_mock_data | Sample data checks. |
| test_not_arrived_guest | A guest who has not arrived cannot make restricted requests. |
| test_orchestrator | Guest requests handled by the Orchestrator. |
| test_out_of_scope | Unsupported requests are declined. |
| test_r4_kitchen_memory | Kitchen follow-up questions and conversation history. |
| test_r5_combined_request | One request that needs Booking and Kitchen information. |
| test_r6_cross_room | Cross-room booking access protection. |
| test_r7_out_of_scope | Weather request is treated as outside the hostel services. |
| test_specialists | Booking and Kitchen have separate tool access. |
| test_tool_call_limit | Specialist tool-call limits and reset behavior. |

The two approval modules are interactive scripts and require keyboard input. When running a batch of modules, be ready to enter A or R when prompted.

Run the automated pytest tests separately:

```powershell
python -m pytest -q
```

The interactive A/R scripts are intended for manual scenario demonstration; the pytest command runs the automated tests collected by pytest.

## 10. Example scenarios and traces

The saved scenarios cover:

1. Ask for booking and room details.
2. Submit a checkout request and approve or reject it.
3. Submit a food order and approve or reject it.
4. Ask whether the kitchen is open and then ask about the menu.
5. Ask one question that needs both Booking and Kitchen information.
6. Verify that a guest cannot access another room's booking.
7. Ask an unrelated question, such as the weather.

The saved outputs for these scenarios are in the **traces/** folder.

**R5 scope note:** The combined Booking and Kitchen scenario retrieves booking information and kitchen/menu information in one conversation. It does not schedule breakfast, place a food order or confirm a 7 AM checkout. The booking dates are read from the static sample data.

## 11. Project folders

```text
hostel-concierge-multi-agent/
├── data/                 Sample guest, menu and kitchen data
├── docs/                 Design note
├── src/
│   ├── agents/           Booking and Kitchen agents
│   ├── approval/         Approval handling
│   ├── mcp_server/       MCP server and tools
│   └── orchestrator/     Main Orchestrator
├── tests/                Scenario and automated tests
├── traces/               Saved scenario outputs
├── README.md
└── requirements.txt
```

Important source files:

- **src/orchestrator/orchestrator.py** – receives guest requests and delegates work to specialists.
- **src/agents/specialists.py** – creates the specialist agents, separate tools and tool-call limits.
- **src/approval/__init__.py** – manages pending approval requests and guest decisions.
- **src/mcp_server/server.py** – provides the MCP tools and checks business rules.

## 12. Current limitations

- The project uses sample data stored in JSON files.
- Approval information is kept in memory and is lost when the application stops.
- Checkout and food-order completion are simulated.
- The system is not connected to a real hotel, payment system or kitchen.
- There is no guest-facing web or mobile application.
- The R5 combined request retrieves information from both specialists; it does not arrange breakfast or schedule checkout.

## 13. Future improvements

- Store guest, booking and approval information in a database.
- Save approval requests so they remain available after a restart.
- Add a web or mobile chat interface for guests.
- Connect to real hotel and kitchen systems.
- Add production authentication, logging and monitoring.

## Repository

https://github.com/saurabhjain374/hostel-concierge-multi-agent
