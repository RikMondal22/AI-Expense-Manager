## The plan of action
START → llm_call ─┬─ no tool calls ───────────────────────────► END
                  ├─ only safe tools ─► tool_node ─┐
                  └─ has record_expense ─► approval ┤ (interrupt)
                                            ├ approved ─► tool_node ─┐
                                            └ rejected ─► reject_node ┤
                                                                      ▼
                         tool_node ─► (too many failures?) ─► escalate (interrupt)
                                  └─► llm_call  ◄────────────────────┘


1. Create tools for get conversion rate api --- done
2. Create tools for convert the rate --- done
3. Create Risky tool that is being able to record the expenses --- done
4. Create the Graph where before record is being pushed to db the approval pending state comes in --- pending
5. Add CLI to the project
6. Add user interface to the project



## Learning keypoints

1. How to connect to external db as Short-term Memory using sqlite3
2. Using the tool how to update or insert data into the database
3. How to handle the tool calling if it fails(even the langgraph toolnode error can be used)
4. How to handle multiple tool call along with conditional routing
5. Retry logic between LLM and the Tool and how to control of exactly when to stop(Retry logic of llm when exactly a tool fails)


## Next Target

1. Add HITL in the save expense track
2. Give a insight of my expenses
3. Adding Long-Term Memory to the system
4. Able to create plan for the month based on the goal