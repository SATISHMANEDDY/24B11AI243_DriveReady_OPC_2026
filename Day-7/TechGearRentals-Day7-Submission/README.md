# Tech Gear AI – Intelligent Rental Assistant

## About My Project

I developed Tech Gear AI as part of my Day 7 Agentic AI workshop. My main objective was to understand how AI agents communicate with each other, maintain conversation context and perform business operations with human approval.

Instead of building a traditional chatbot, I wanted to create an intelligent conversational assistant that understands natural language, responds to different kinds of questions and helps customers rent technology equipment.

## What I Implemented

- Natural language conversations using Groq LLM.
- Context-aware responses and conversation memory.
- Understanding spelling mistakes and informal messages.
- English, Telugu, Tenglish and Hinglish communication.
- Product enquiries and rental price calculations.
- Multi-agent architecture using LangGraph.
- Shared state and agent hand-offs.
- Human-in-the-Loop approval.
- Workflow interruption and resumption.
- Rental information validation.
- Approved booking storage using CSV.
- Error handling and private debugging logs.
- Automated test cases.

## Technologies I Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Groq API | AI model integration |
| GPT-OSS 120B | Natural language understanding |
| LangChain | LLM integration |
| LangGraph | Agent workflow management |
| Pydantic | Data validation |
| CSV | Local booking storage |
| Unittest | Automated testing |
| VS Code | Development environment |

## How My Project Works

When a customer sends a message, the Sales and Support Agent understands the customer's intention and generates a relevant response.

If the customer wants to rent a product, the agent collects the required information, validates the details and calculates the rental amount.

The rental request is then forwarded for owner approval. Once the owner approves the request, the Operations Agent saves the booking. If the owner rejects it, the booking is not saved.

This ensures that the AI cannot independently confirm a rental without human approval.

## Product Catalogue

| Product | Rental Price per Day |
|---|---:|
| Camera | ₹1,200 |
| PS5 | ₹800 |
| iPhone | ₹1,000 |
| Laptop | ₹700 |
| Drone | ₹1,500 |
| Projector | ₹900 |
| Speaker | ₹500 |

These prices are sample values used for my academic prototype.

## What I Learned

Through this project, I gained practical knowledge of:

- Building conversational AI applications.
- Integrating LLMs into Python applications.
- Managing multiple agents using LangGraph.
- Maintaining conversation history and shared state.
- Implementing conditional routing.
- Using checkpoints, interrupts and resume commands.
- Implementing human approval in AI workflows.
- Handling API errors and structured output validation.
- Organizing, debugging and testing Python applications in VS Code.

## Challenges I Faced

During development, I encountered several issues related to structured output, Groq API responses, Pydantic validation and conversation memory.

Initially, the chatbot generated repeated greetings instead of responding to the customer's actual message. I worked on improving the message-handling logic and conversation context.

I also addressed null-value validation errors and separated internal debugging messages from customer-facing responses.

These challenges helped me better understand how LLM-based applications work and how to handle unexpected AI responses.

## How to Run My Project

1. Create a Python virtual environment.
2. Install the dependencies from `requirements.txt`.
3. Configure the Groq API key in a `.env` file.
4. Run `app.py`.

To start the application:

`python app.py`

To execute automated tests:

`python -m unittest discover -s tests -v`

## Current Limitations

Currently, my project runs locally through a terminal interface. Conversation memory is maintained during the active session, owner approval is simulated, and booking information is stored in a CSV file.

The application does not currently support live inventory, online payments or web search.

Final runtime testing and automated test verification are pending.

## Future Improvements

In the future, I would like to improve this project by implementing:

- A modern web-based chatbot interface.
- Persistent conversation memory.
- Customer and owner authentication.
- PostgreSQL database integration.
- Real-time inventory management.
- A separate owner approval dashboard.
- AWS cloud deployment.
- Marketing and supervisor agents.

## Conclusion

My main goal in developing this project was to gain hands-on experience with Agentic AI rather than simply building a basic chatbot.

This project helped me explore how conversational AI, multiple agents, business logic and human decision-making can work together within a single application.

---

**Developed by:** Veera Venkata Satish

**Department:** B.Tech – Artificial Intelligence and Machine Learning

**University:** Aditya University

**Workshop:** Agentic AI – Day 7

**Topic:** VS Code, Agent Hand-offs and Human-in-the-Loop Approval