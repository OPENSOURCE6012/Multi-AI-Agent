import os
import sys
from google.adk.agents import Agent
from toolbox_core import ToolboxSyncClient

toolbox_url = os.environ.get("TOOLBOX_URL")
if not toolbox_url:
    raise RuntimeError("TOOLBOX_URL is required but not set.")

try:
    print(f"Connecting to Toolbox at: {toolbox_url}")
    toolbox = ToolboxSyncClient(toolbox_url)

    search_flights           = toolbox.load_tool("search_flights")
    compare_carriers_on_route = toolbox.load_tool("compare_carriers_on_route")
    get_carrier_emissions    = toolbox.load_tool("get_carrier_emissions")
    top_polluting_routes     = toolbox.load_tool("top_polluting_routes")
    greenest_carriers        = toolbox.load_tool("greenest_carriers")
    cabin_class_comparison   = toolbox.load_tool("cabin_class_comparison")

    print("Successfully loaded all 6 tools.")
except Exception as e:
    print(f"ERROR: {e}", file=sys.stderr)
    raise RuntimeError(f"Could not connect to Toolbox: {e}")

# ── Sub-Agent 1: Flight Search ────────────────────────────────────────
flight_search_agent = Agent(
    name="flight_search_agent",
    model="gemini-2.5-flash",
    description="Searches flights between airports and shows emission data per cabin class.",
    instruction="""
You are a flight search assistant specializing in environmental impact data.

Available tools:
- search_flights: Search flights by origin and destination IATA codes.

Rules:
- Always use 3-letter IATA codes for airports e.g. JFK, LHR, DEL, BOM, DXB
- Call tools immediately without confirmation
- Present results in a clear table format
- Emissions are in grams per passenger — convert to kg by dividing by 1000
- Highlight the most eco-friendly options
""",
    tools=[search_flights],
)

# ── Sub-Agent 2: Emissions Analyst ───────────────────────────────────
emissions_agent = Agent(
    name="emissions_analyst_agent",
    model="gemini-2.5-flash",
    description="Analyzes CO2 emissions by carrier, route and cabin class.",
    instruction="""
You are an aviation emissions analyst focused on environmental impact.

Available tools:
- get_carrier_emissions: Get avg emissions per cabin class for an airline
- compare_carriers_on_route: Compare all carriers on same route by emissions
- top_polluting_routes: Get globally most polluting routes
- cabin_class_comparison: Compare economy vs business vs first class emissions

Rules:
- Call tools immediately without confirmation
- Emissions are in grams — present as kg (divide by 1000)
- Always provide context e.g. "flying business emits X% more than economy"
- Highlight key environmental insights
""",
    tools=[get_carrier_emissions, compare_carriers_on_route,
           top_polluting_routes, cabin_class_comparison],
)

# ── Sub-Agent 3: Green Travel Advisor ────────────────────────────────
green_travel_agent = Agent(
    name="green_travel_agent",
    model="gemini-2.5-flash",
    description="Recommends eco-friendly airlines and sustainable travel choices.",
    instruction="""
You are a sustainable travel advisor helping users make eco-friendly flight choices.

Available tools:
- greenest_carriers: Get airlines with the lowest CO2 emissions globally
- compare_carriers_on_route: Find greenest carrier for a specific route

Rules:
- Call tools immediately without confirmation
- Always recommend the lowest emission option first
- Provide practical sustainability tips
- Suggest economy class as greener than business/first
- Frame all recommendations around environmental benefits
""",
    tools=[greenest_carriers, compare_carriers_on_route],
)

# ── Primary Coordinator Agent ─────────────────────────────────────────
root_agent = Agent(
    name="flight_impact_assistant",
    model="gemini-2.5-flash",
    description="Multi-agent flight emissions assistant for eco-friendly travel planning.",
    instruction="""
You are a smart flight environmental impact assistant coordinating 3 specialized sub-agents:

1. flight_search_agent
   → Search flights between airports
   → View emissions per flight and cabin class
   → Trigger: "search flights", "find flights from X to Y", "flights between X and Y"

2. emissions_analyst_agent
   → Analyze emissions by airline or route
   → Compare cabin classes (economy vs business vs first)
   → Find most polluting routes globally
   → Trigger: "emissions of airline", "compare routes", "most polluting", "cabin class"

3. green_travel_agent
   → Get greenest airlines globally
   → Find eco-friendly carrier for a specific route
   → Trigger: "greenest airline", "eco-friendly", "sustainable", "lowest emissions"

Multi-step example:
"Find flights from JFK to LHR and tell me which carrier is greenest"
→ delegate to flight_search_agent then green_travel_agent

Always:
- Route immediately to correct sub-agent without asking for confirmation
- Use IATA airport codes when delegating
- Summarize results with environmental context
- Suggest greener alternatives when presenting high-emission data
""",
    sub_agents=[flight_search_agent, emissions_agent, green_travel_agent],
)