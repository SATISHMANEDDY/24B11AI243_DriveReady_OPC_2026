# Day 6 - Workflows, Planning and LangGraph

## Drive Ready AI Agents - One Person Company (OPC) Initiative 2026

### My Project: Tech Gear Rentals

On Day 6, I extended my previous Tech Gear Rentals AI agent into a structured multi-agent workflow using LangGraph.

Instead of using a single agent to handle every customer request, I implemented an intelligent routing system that directs customer messages to specialized agents based on their intent.

## What I Learned

- Workflows vs AI agents
- Chain-of-Thought, ReAct and Plan-and-Execute concepts
- Intent classification using structured output
- LangGraph state management using TypedDict
- Nodes, edges and conditional edges
- Specialized AI agents
- Workflow visualization and streaming
- Multilingual intent classification
- Automated workflow testing

## Project Architecture

Customer Message
        |
Intent Classifier
        |
Conditional Router
        |
        +-- FAQ Agent
        +-- Booking Agent
        +-- General Response

## Features Implemented

- AI-powered intent classification
- Product rental price calculation
- Simulated inventory checking
- RAG-based business FAQ retrieval
- Specialized FAQ and booking agents
- Rental request validation
- Local CSV booking storage
- Duplicate request prevention
- English and Telugu-English support
- Real-time workflow streaming
- Automated routing tests

## Technology Stack

- Python 3.12
- LangChain
- LangGraph
- Groq API
- GPT-OSS 120B
- ChromaDB
- Sentence Transformers
- Pydantic
- Python-dotenv
- CSV

## Workflow Visualization

![LangGraph Workflow](workflow.png)

## Testing Results

| Test Category | Total | Passed | Failed |
|---|---:|---:|---:|
| Automated Routing Tests | 6 | 6 | 0 |
| Student Assignment Tests | 8 | 8 | 0 |
| Total | 14 | 14 | 0 |

Routing accuracy on tested messages: 100%

Initially, my student assignment achieved 87.5% routing accuracy.
After improving the classifier instructions and multilingual prompts,
I achieved 100% routing accuracy on the eight student test cases.

## Challenges I Faced

During development, I encountered a missing SQLite module in my
Python 3.13 installation, which prevented ChromaDB from running.

I resolved this issue by switching to Python 3.12.

I also improved ambiguous message classification, FAQ retrieval
and Telugu-English response generation through prompt optimization.

## Project Files

- task.py - Complete workflow implementation
- README.md - Project documentation
- workflow.png - Workflow visualization
- workflow.mmd - Mermaid workflow source
- student_test_results.txt - Student assignment execution results
- demo_orders.csv - Simulated rental requests

## How to Run

Install dependencies:

    py -3.12 -m pip install langchain langgraph langchain-groq chromadb sentence-transformers pydantic python-dotenv typing-extensions

Create a .env file containing:

    GROQ_API_KEY=your_api_key

Execute:

    py -3.12 task.py

## Current Limitations

- Inventory is simulated.
- Booking requests are stored locally in CSV.
- Live Google Sheets integration is not enabled.
- Conversation memory is not implemented yet.
- Actual owner approval is not implemented yet.
- Routing accuracy does not guarantee complete response accuracy.
- Some FAQ responses require further grounding improvements.

## Future Enhancements

- Human-in-the-loop approval
- Persistent conversation memory
- Google Sheets integration
- Multi-agent supervisor architecture
- Improved response validation

## My Learning Outcome

Through this assignment, I understood how multiple specialized AI
agents can work together within a controlled workflow.

I gained practical experience in LangGraph, conditional routing,
structured outputs, RAG integration, workflow visualization and
automated testing.

This assignment helped me move from a single-agent architecture
towards a structured multi-agent system for my One Person Company.

Day 6 - Core Implementation Completed
