# Day 2 – Prompts, Memory and Python for AI Agents

**Roll Number:** 24B11AI243  
**Program:** Drive Ready OPC 2026  
**Business:** Tech Gear Rentals

## My objective

On Day 2, I worked on upgrading my Day-1 AI assistant into an interactive chatbot that can remember customer conversations, answer rental questions and extract structured information.

## My practical tasks

1. **System prompt comparison:** I used the Sweet Crumbs bakery example to compare responses with and without the RULES section for a one-hour delivery request.
2. **Few-shot prompting:** I built a classifier using three examples and prepared five new customer messages to classify as order, question or complaint.
3. **JSON extraction:** I implemented order extraction using the fields `name`, `item`, `qty`, `date` and `eggless`, with `json.loads()` and exception handling.
4. **Memory trimming:** I implemented a limited-history experiment using `MAX_TURNS = 2` to study how excluding older messages affects recall.
5. **My OPC chatbot:** I developed Tech Gear Rentals using a Python catalogue, a system prompt, a price calculation function with type hints and a docstring, a logging decorator and an interactive chat loop.

## My testing and observations

- My price calculation function returned Rs 2,000 for a two-day PS5 rental.
- My chatbot recalled the customer name Kavitha and the requested PS5 in the conversation history test.
- In the final interactive test, the chatbot responded to laptop rental and document-related questions and exited correctly when I entered `quit`.
- I noticed that it also answered an unrelated question about the Pythagoras theorem. I learned that the system prompt needs a clearer business-only scope rule.
- The chatbot quoted a gaming laptop price using the general laptop catalogue entry. More specific product information would improve accuracy.

The catalogue prices are demonstration values for my academic prototype. The exact outputs of the prompt comparison, classification, JSON and limited-memory experiments are not recorded here.

## Technologies used

- Python and Google Colab
- Groq API and OpenAI Python SDK
- Model: `openai/gpt-oss-20b`
- Python dictionaries, JSON, functions, decorators and exception handling

## How to run

Install the dependency using `pip install openai`, then run `python task.py` (or execute the original notebook cells in Google Colab). Enter a valid Groq API key when prompted. Keep the key private and never commit it to GitHub. Type `exit`, `quit` or `bye` to end the interactive chatbot.

## What I learned

I understood how system, user and assistant messages work together, how few-shot examples guide responses, how JSON makes model output usable by Python, and how conversation history provides temporary memory. I also learned why error handling and clear business rules matter when developing AI applications.

## Next step

I will prepare ten customer questions and my business catalogue for Day 3, where I will learn how a chatbot becomes an AI agent.
