BOOKINGS = {"K7Q2ZD": {"flight": "ZPL212", "fare": "Y", "route": "DXB-LHR"}, ...}
FLIGHTS  = {"ZPL212": {"status": "cancelled"}, "ZPL118": {"status": "on_time"}, ...}
SCALE = float(os.environ.get("TOOL_LATENCY_SCALE", "1"))

def fare_rules(fare_class):
    clause = f"Fare {fare_class}: changes allowed before departure for a fee; ..."
    return "\n".join(f"{i}. {clause}" for i in range(400))   # the long-prefill tool

TOOLS = [...]          # 4 JSON schemas, always in this order: part of the prefix
FUNCS = {"get_booking": (get_booking, 0.2), ..., "fare_rules": (fare_rules, 0.5)}

def run_tool(name, args):
    fn, delay = FUNCS[name]
    time.sleep(delay * SCALE)
    return json.dumps(fn(**args))