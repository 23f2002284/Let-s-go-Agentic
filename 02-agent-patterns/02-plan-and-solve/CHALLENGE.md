# Challenge 02-02 · Mid-Flight Dynamic Replanner on Step Failure

> **Domain:** Logistics & Scheduling · **Builds on:** [main.py](main.py)

## Why This Matters

Static plans fail in the real world the moment Step 2 hits a closed road, out-of-stock item, or failed API call — a production planner must **replan** from the failure observation.

## Your Mission

1. Give the Executor a mock logistics toolset (`check_flight(route)`, `book_venue(city)`, `reserve_catering(city)`), where Step 2 intentionally fails (`"Venue Sold Out in Austin"`).
2. Add a `replan(user_query, completed_steps, failed_step, error)` method invoked whenever an executor step returns an error, replacing the remaining steps dynamically (capped at `max_replans=2`).
3. Verify the agent recovers (e.g., switches city or date) and completes all remaining steps cleanly.
