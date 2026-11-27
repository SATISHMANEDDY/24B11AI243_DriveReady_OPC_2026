# Day 5 – Memory and RAG

**Drive Ready AI Agents – OPC Initiative 2026**  
**Roll Number:** 24B11AI243  
**My Business:** Tech Gear Rentals

## What I worked on

Today I extended my Tech Gear Rentals AI agent with conversation memory and Retrieval-Augmented Generation (RAG). My goal was to make the assistant retrieve business information instead of guessing policies and remember customer details within separate conversations.

## My implementation

- I used The Little Lantern PDF to practise text extraction, chunking, embeddings and semantic search with FAISS.
- I used Sentence Transformers (MiniLM and MPNet) to explore text embeddings.
- I prepared 20 sample business facts and stored them in ChromaDB, one fact per chunk.
- I added a `search_faq` tool to retrieve relevant business policies.
- I integrated rental price calculation, simulated inventory checking and Google Sheets order logging with Pydantic validation.
- I used LangGraph `InMemorySaver` and separate thread IDs to support independent customer conversations.
- I tested questions outside the knowledge base and instructed the agent to check with the owner when information is missing.

## My PDF retrieval results

For the question about why Arjun's grandmother lit the lantern, my FAISS search returned these cosine similarity scores:

| Chunk | Similarity |
| --- | ---: |
| 1 | 0.7623 |
| 2 | 0.7513 |
| 3 | 0.5695 |

## My final test results

| Metric | Result |
| --- | ---: |
| Total tests | 20 |
| Passed | 17 |
| Failed | 3 |
| Pass rate | 85% |
| Target | 80% |
| Unexpected order rows | 0 |

I achieved the required pass-rate target. Three tests still need improvement. The tests use keyword matching, so passing does not guarantee complete answer correctness.

## How to run

Open the Python code in Google Colab and execute the cells in order. Install the required packages, enter a valid Groq API key privately, upload the PDF when needed and authenticate Google Sheets using your own Google account. Do not commit API keys or credentials.

## Optional visualization

`TechGear_RAG_Working.html` is an educational demonstration of the RAG pipeline. It can be opened in a browser and uses simulated responses rather than live API calls.

## What I learned

I learned how embeddings represent meaning, how vector databases retrieve relevant information, and how RAG helps ground AI responses in business knowledge. I also learned how thread IDs separate customer conversations and how automated tests help identify areas for improvement.

## Current limitations

This is an academic prototype with sample prices and simulated inventory. Conversation memory and the final in-memory ChromaDB collection reset when the runtime restarts. Rental requests require owner approval; duplicate prevention is prompt-based and advance-notice validation is calendar-based.

## Next step

I will prepare a rental booking workflow for Day 6 and explore LangGraph workflows.
