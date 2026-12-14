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
3. Create Risky tool that is being able to record the expenses ---pending

4. Create the Graph where before record is being pushed to db the approval pending state comes in 







## Learning keypoints

1. How to connect to external db as checkpointer like sqlite3
2. Using the tool how to update or insert data into the database
3.  How to handle the tool calling if it fails(even the langgraph toolnode error can be used)
4. How to hadle multiple tool call along with conditional routing