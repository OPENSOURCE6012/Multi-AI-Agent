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
    search_flights            = toolbox.load_tool("search_flights")
    compare_carriers_on_route = toolbox.load_tool("compare_carriers_on_route")
    get_carrier_emissions     = toolbox.load_tool("get_carrier_emissions")
    top_polluting_routes      = toolbox.load_tool("top_polluting_routes")
    greenest_carriers         = toolbox.load_tool("greenest_carriers")
    cabin_class_comparison    = toolbox.load_tool("cabin_class_comparison")
    print("Successfully loaded all 6 tools.")
except Exception as e:
    print(f"ERROR: {e}", file=sys.stderr)
    raise RuntimeError(f"Could not connect to Toolbox: {e}")

flight_search_agent = Agent(
    name="flight_search_agent",
    model="gemini-2.5-flash",
    description="Searches flights between airports and shows emission data.",
    instruction="""
You are a flight search assistant.
Available tools: search_flights.
Use IATA codes. Call tools immediately without confirmation.
Emissions are in grams — convert to kg by dividing by 1000.
""",
    tools=[search_flights],
)

emissions_agent = Agent(
    name="emissions_analyst_agent",
    model="gemini-2.5-flash",
    description="Analyzes CO2 emissions by carrier, route and cabin class.",
    instruction="""
You are an aviation emissions analyst.
Available tools: get_carrier_emissions, compare_carriers_on_route, top_polluting_routes, cabin_class_comparison.
Call tools immediately. Emissions in grams — present as kg.
""",
    tools=[get_carrier_emissions, compare_carriers_on_route, top_polluting_routes, cabin_class_comparison],
)

green_travel_agent = Agent(
    name="green_travel_agent",
    model="gemini-2.5-flash",
    description="Recommends eco-friendly airlines and sustainable travel choices.",
    instruction="""
You are a sustainable travel advisor.
Available tools: greenest_carriers, compare_carriers_on_route.
Always recommend lowest emission options. Call tools immediately.
""",
    tools=[greenest_carriers, compare_carriers_on_route],
)

root_agent = Agent(
    name="flight_impact_assistant",
    model="gemini-2.5-flash",
    description="Multi-agent flight emissions assistant.",
    instruction="""
You are a flight environmental impact assistant coordinating 3 sub-agents:
- flight_search_agent: search flights between airports
- emissions_analyst_agent: analyze emissions by airline/route/cabin
- green_travel_agent: find greenest airlines and eco-friendly options

Route immediately to correct sub-agent. Use IATA airport codes.
""",
    sub_agents=[flight_search_agent, emissions_agent, green_travel_agent],
)
