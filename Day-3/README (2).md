# Day 3 – Your First Agent and LangChain

**Roll Number:** 24B11AI243  
**Workshop:** Drive Ready AI Agents – OPC 2026  
**Business:** Tech Gear Rentals

## Objective

On Day 3, I worked on rebuilding my Tech Gear Rentals chatbot using LangChain, conversation memory and automated testing. I explored the difference between a chatbot and an agent.

## Practical tasks

1. Rebuilt my business assistant using ChatGroq, ChatPromptTemplate, MessagesPlaceholder and StrOutputParser.
2. Created ten customer test cases in `tests.csv` and implemented keyword-based pass-rate calculation.
3. Added a scope-control rule to the system prompt to restrict answers to my rental business and compared the test results.
4. Configured temperature 1.0 for two test runs to study response variability.
5. Identified suitable business tasks for plain Python code, a single LLM call and an AI agent.

## Test results

| Experiment | Pass rate |
|---|---|
| Original prompt | Record Colab output |
| Improved prompt | Record Colab output |
| Temperature 1.0 – Run 1 | Record Colab output |
| Temperature 1.0 – Run 2 | Record Colab output |

The test checks expected keywords, so a passing result does not guarantee that the entire answer is correct.

## Agent or not?

| Business task | Approach |
|---|---|
| Calculate rental price | Plain Python code |
| Answer customer questions | One LLM call |
| Check availability and process a booking | AI agent |

## Preparation for Day 4

I prepared `get_price()` and `check_availability()` with type hints and docstrings. The inventory and rental prices are demonstration data. The Day 3 agent has no connected tools yet and cannot actually process bookings.

## Technologies used

Python, Google Colab, LangChain, Groq, GPT-OSS-20B, CSV, pandas and Matplotlib.

## How to run

Install dependencies:

```bash
pip install langchain langchain-groq pandas matplotlib
```

Run `python task.py` after removing or commenting out notebook-only installation commands. Enter the Groq API key securely when prompted. The script generates `tests.csv` automatically. In a regular Python script, replace notebook-only display calls with `print()` if necessary.

## My learning outcomes

I learned how LangChain connects prompts, models and output parsers, how conversation history provides memory, and how automated tests help evaluate prompt changes. I also learned why simple calculations should use normal code instead of an AI agent.
