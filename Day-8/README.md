# TechGear Rentals AI — Day 8

## Context-Aware Multi-Agent Conversational AI System

**Agentic AI Workshop | Day 8 | Version 3.0**

## Project Overview

As part of Day 8 of my Agentic AI workshop, I upgraded my existing TechGear Rentals AI application into an intelligent, context-aware multi-agent conversational system using LangChain, LangGraph, Groq and ChromaDB.

My objective was to develop an AI-powered rental business assistant that can understand customer requirements, remember previous conversations, dynamically respond to user messages, generate marketing content and manage rental bookings with human approval.

Instead of building a traditional chatbot with predefined responses, I implemented a multi-agent architecture where specialized AI agents collaborate to handle different business responsibilities.

## What I Implemented on Day 8

- Multi-agent system using LangGraph.
- AI-powered supervisor for intelligent agent routing.
- Sales and Customer Support Agent.
- Marketing Agent.
- Operations Agent.
- Continuous conversational interface.
- Context-aware dynamic responses.
- Shared conversation memory.
- Structured booking information extraction.
- Human-in-the-loop approval mechanism.
- Automated rental price calculation.
- CSV-based booking storage.
- Automatic invoice generation.
- ChromaDB-based FAQ retrieval.
- Multilingual response instructions.
- Recursion limit management.
- Application logging and debugging.
- Automated unit testing.

## Problem Statement

Small rental businesses often face difficulties managing customer enquiries, calculating rental prices, maintaining booking records and creating promotional content manually.

I wanted to explore how multiple specialized AI agents could collaborate to automate these activities while maintaining human control over important business decisions.

## Proposed Solution

I developed TechGear Rentals AI as a centralized conversational assistant that intelligently identifies user intent and routes requests to the appropriate AI agent.

The system maintains conversation history, collects booking information across multiple interactions and requires owner approval before confirming rental bookings.

## Multi-Agent Architecture

### 1. Supervisor Agent

The Supervisor Agent acts as the central decision-making component.

Its responsibilities include:

- Understanding user intent.
- Analysing conversation context.
- Selecting the appropriate AI agent.
- Coordinating the workflow.
- Preventing direct access to booking operations without approval.

### 2. Sales and Support Agent

I designed this agent to handle customer-facing interactions.

Its responsibilities include:

- Answering customer enquiries.
- Providing rental prices.
- Recommending products.
- Retrieving business FAQs.
- Providing business operating hours.
- Collecting customer booking details.
- Understanding follow-up messages.
- Managing pending booking modifications and cancellations.

### 3. Marketing Agent

The Marketing Agent helps generate promotional content for the rental business.

Its capabilities include:

- Instagram captions.
- Promotional messages.
- Advertisements.
- Social media content.
- Marketing campaign ideas.
- Product descriptions and hashtags.

The agent generates content drafts without automatically publishing them.

### 4. Operations Agent

The Operations Agent handles approved rental bookings.

Its responsibilities include:

- Verifying owner approval.
- Saving confirmed booking records.
- Generating rental invoices.
- Maintaining booking information.
- Preventing unauthorized booking confirmation.

## System Workflow

User Message → Conversation Memory → AI Supervisor → Specialized Agent → Response

For rental bookings:

Customer Request → Booking Details Extraction → Price Calculation → Owner Approval → Operations Agent → CSV Storage → Invoice Generation

If the owner rejects the request, the booking is not saved.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| LangChain | AI agent development and tool integration |
| LangGraph | Multi-agent workflow orchestration |
| Groq API | LLM inference |
| GPT-OSS-120B | Language model |
| ChromaDB | Vector database and FAQ retrieval |
| Pydantic | Structured output and data validation |
| CSV | Persistent booking storage |
| Python Logging | Application monitoring |
| Unittest | Automated testing |
| VS Code | Development environment |
| Git and GitHub | Version control |

## Rental Product Catalogue

| Product | Daily Rental Price |
|---|---:|
| Camera | ₹800 |
| PS5 | ₹1,000 |
| iPhone | ₹1,200 |
| Laptop | ₹700 |
| Drone | ₹1,500 |
| Projector | ₹600 |
| Speaker | ₹400 |

These prices are sample business data used for my academic prototype.

## Conversation Memory

One of the major improvements I implemented on Day 8 was conversation memory.

The previous application processed requests independently. In this version, I introduced a persistent session identifier and shared conversation history using LangGraph's InMemorySaver.

This allows the AI to interpret follow-up messages based on previous interactions.

Example conversation:

**Customer:** I want to book a camera.

**AI:** How many days do you need it for?

**Customer:** 3 days.

**AI:** How many cameras would you like to rent?

**Customer:** 2 cameras.

**AI:** May I know your name?

**Customer:** My name is Rahul.

**AI:** Your total rental cost is ₹4,800. Your booking requires owner approval.

This is an illustrative conversation. Actual responses are dynamically generated.

## Human-in-the-Loop Approval

I implemented a human approval mechanism using LangGraph interrupts.

Before confirming a rental booking, the application pauses execution and requests an owner decision.

- Approved: The booking is saved and an invoice is generated.
- Rejected: The booking is declined without saving the record.

This demonstrates how AI automation can operate with human oversight.

## CSV Booking Storage

Approved rental bookings are stored in `data/bookings.csv`.

The booking record contains:

- Booking ID
- Customer name
- Product
- Rental duration
- Quantity
- Total rental amount
- Booking status
- Creation timestamp

I verified the CSV booking workflow during development.

## Project Structure

    TechGearRentals-Day8/
    |
    |-- app.py
    |-- agents.py
    |-- team.py
    |-- tools.py
    |-- graph.py
    |
    |-- data/
    |   |-- bookings.csv
    |   |-- chroma/
    |
    |-- tests/
    |   |-- test_v3.py
    |
    |-- debug.log
    |-- test_report.txt
    |-- requirements.txt
    |-- .env
    |-- .gitignore
    |-- README.md

The graph.py file is retained from my previous implementation. The Day 8 application uses team.py for multi-agent orchestration.

Local environment files, booking records, logs and generated database files should not be committed to GitHub.

## Running the Application

Navigate to the project directory:

    cd "D:\Users\DELL\TechGearRentals-Day8"

Activate the virtual environment:

    .\.venv\Scripts\Activate.ps1

Run the application:

    python app.py

The application requires a configured Groq API key in the local .env file.

## Available Chat Commands

| Command | Description |
|---|---|
| /help | Display available commands |
| /history | View conversation history |
| /new | Start a new conversation |
| /exit | Exit the application |

## Automated Testing

I implemented 13 automated unit tests to validate important application components.

| Test Case | Result |
|---|---|
| Booking approval | PASS |
| Booking approval routing | PASS |
| Booking details validation | PASS |
| Conversation memory | PASS |
| Booking rejection | PASS |
| Graph initialization | PASS |
| Invalid duration handling | PASS |
| Marketing agent routing | PASS |
| Conversation memory limit | PASS |
| Authorized operations | PASS |
| Unauthorized operations prevention | PASS |
| Rental price calculation | PASS |
| Sales agent routing | PASS |

### Test Summary

- Total test cases: 13
- Passed: 13
- Failed: 0
- Success rate: 100%
- Recorded execution time: 0.003 seconds
- Final result: PASS

Run the automated tests using:

    python -m unittest discover -s tests -p "test_v3.py" -v

The automated tests validate application logic. They do not guarantee the accuracy of every dynamically generated AI response.

## Challenges I Faced

During development, I encountered several technical challenges:

- Compatibility issues between Day 7 and Day 8 modules.
- Import errors caused by outdated application code.
- Maintaining shared conversation context.
- Extracting structured booking details from natural language.
- Coordinating multiple AI agents.
- Managing human approval before booking confirmation.
- Discovering and executing automated test cases.

I addressed these challenges by restructuring the application, updating agent workflows, implementing shared state and validating individual components through automated testing.

## What I Learned

Through Day 8, I gained practical experience in:

- Designing multi-agent AI systems.
- Understanding supervisor-based agent orchestration.
- Implementing shared state in LangGraph.
- Managing conversational memory.
- Building context-aware AI applications.
- Integrating LLMs with external tools.
- Implementing human-in-the-loop workflows.
- Validating structured AI outputs.
- Managing application logs.
- Performing automated software testing.

I also understood the importance of combining AI-driven decision-making with deterministic business logic and human oversight.

## Current Limitations

- Conversation memory is maintained during the running application session and is not retained after restarting.
- Owner approval is simulated through the terminal.
- Separate customer and owner authentication is not implemented.
- The application does not track real-time product inventory.
- Online payment processing is not implemented.
- The application currently operates as a local academic prototype.

## Future Enhancements

- Telegram chatbot integration.
- Google Sheets integration.
- Gmail notifications.
- Web-based conversational interface.
- Persistent conversation database.
- Role-based