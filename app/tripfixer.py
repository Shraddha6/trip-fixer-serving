SYSTEM = ("You are TripFixer, the disruption desk for Zephyrline. "
          "Call get_booking first, then flight_status. Use search_rebooking only "
          "if the flight is cancelled. Call fare_rules only for fee or refund "
          "questions. Answer in under 80 words.")      # static: no dates, names, PNRs

SCENARIOS = (   # (tenant, class, request): like crew_flood's ROLES
    ("skyhop",      "interactive", "Flight ZPL212 is cancelled. PNR K7Q2ZD. Rebook me."),
    ("globetrek",   "interactive", "PNR M3X9PL: what is the change fee on my fare?"),  # long
    ("budgetwings", "interactive", "Is my flight on time? PNR B2T7QA."),               # short
    ("ops-storm",   "batch",       "Storm sweep: check PNR R8W4NE, propose a rebooking."),
)

def _post(payload):                       # returns (status, body, headers), never raises
    ...urllib like crew_flood, but catch HTTPError → (e.code, {}, dict(e.headers))

def run_session(tenant, klass, request):
    session = uuid.uuid4().hex[:8]
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": request}]
    for step in range(6):
        status, body, hdrs = _post({"model": _model(), "messages": messages,
                                    "tools": TOOLS, "max_tokens": 256,
                                    "tenant": tenant, "priority": klass,
                                    "session": session, "step": step})
        if status == 429 and klass == "batch":
            time.sleep(float(hdrs.get("Retry-After", 1))); continue
        if status != 200:
            return {"session": session, "tenant": tenant, "status": status, "steps": step}
        msg = body["choices"][0]["message"]
        messages.append(msg)
        calls = msg.get("tool_calls") or []
        if not calls:                                        # final answer
            return {"session": session, "tenant": tenant, "status": 200, "steps": step + 1}
        for c in calls:                                      # observe
            out = run_tool(c["function"]["name"], json.loads(c["function"]["arguments"] or "{}"))
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": out})
    return {"session": session, "tenant": tenant, "status": "max_steps", "steps": 6}

def main():   # same as crew_flood: --rounds, --workers, ThreadPoolExecutor, print summary