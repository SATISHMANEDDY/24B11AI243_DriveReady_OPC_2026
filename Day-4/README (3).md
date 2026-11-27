# Day 4 – Tools, Structured Output and Google Sheets

**Roll Number:** 24B11AI243  
**Workshop:** Drive Ready OPC 2026  
**Business:** Tech Gear Rentals

## What I worked on

On Day 4, I worked on upgrading my rental chatbot into a tool-enabled AI agent using LangChain and Groq. My aim was to make the assistant perform actual tasks instead of only generating text.

## Tasks

1. Converted my Day 3 price calculation and availability functions into LangChain tools using `@tool`, type hints and docstrings.
2. Created a Pydantic rental order model with customer name, product, quantity, rental duration and pickup date. Prepared five messy customer messages to test structured extraction.
3. Integrated Google Sheets using gspread and implemented a `log_order` tool to validate rental requests, calculate starting prices and save records with Pending Owner Approval status.
4. Created an experimental tool named `tool1` with the docstring `does stuff` to compare tool selection against a descriptive tool. Restored the original tools afterward.
5. Used `pretty_print()` and message inspection to examine the agent trace and count tool calls and model calls.

## Additional work

I added conversation memory, API error handling, an interactive chatbot and tests for unknown products, missing details, invalid quantities and unavailable stock. I also prepared code to extend the Day 3 test CSV.

## Example

A request for one PS5 for two days should produce a starting rental total of Rs 2,000. A valid booking request can be logged in Google Sheets for owner approval.

## Results and observations

- Successfully generated `business_facts.txt` containing 20 business facts for Day 5 RAG preparation.
- The expected behavior is to reject invalid requests and avoid saving incomplete orders.
- Actual Google Sheets results, tool-selection comparison and model/tool call counts should be checked against my notebook outputs; numerical results are not recorded here.

## How to run

Open `task.py` in Google Colab and execute the code in order. Install `langchain`, `langchain-groq`, `gspread`, `pydantic` and `pandas`. Enter your own Groq API key securely and authenticate your Google account when prompted. Do not commit credentials. The code uses Colab-specific authentication and is not intended to run unchanged as a standalone local Python script.

## Limitations

This is an academic prototype with sample prices and simulated inventory. Logging a request does not reserve stock or confirm a booking. Duplicate prevention is prompt-based, and the advance-notice check uses calendar dates rather than an exact 24-hour interval.

## What I learned

I learned how an AI agent can use Python functions, validate structured data and connect to an external service. I also learned why clear tool descriptions and input validation are important when an agent performs actions.

## Next step

Day 5 – Retrieval-Augmented Generation (RAG), using the business knowledge base generated today.
