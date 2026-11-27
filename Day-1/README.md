# Day 1 – LLM Fundamentals and First API Call

**Roll Number:** 24B11AI243  
**Program:** Drive Ready OPC 2026 | Aditya University

## What I learned

On Day 1, I explored how Large Language Models work and how to connect them to a Python application using the Groq API. I used Google Colab, the OpenAI Python SDK and the `openai/gpt-oss-20b` model.

## My experiments

1. **Temperature:** I explored how temperature values of 0.2 and 1.2 influence the creativity and consistency of generated responses.
2. **Hallucinations:** I explored how providing or removing business facts in a system prompt affects the reliability of answers.
3. **Conversation memory:** I learned how passing previous messages helps an LLM retain conversational context.
4. **Token usage:** I explored how to compare prompt token consumption for English and Telugu questions.
5. **Business assistant:** I built a customer support assistant for my OPC idea, Tech Gear Rentals, using five business facts and three rules.

## My OPC idea – Tech Gear Rentals

My idea is to provide technology products such as cameras, PS5 consoles, laptops, iPhones, drones and projectors on rent. I designed a system prompt to help customers get answers about rental prices, required documents and booking policies.

I successfully tested the assistant with three customer questions covering PS5 rental pricing, identity documents and drone bookings. The prices and policies used are sample values for this prototype.

## How to run

- Install the OpenAI Python SDK using `pip install openai`.
- Configure a private Groq API key using Google Colab Secrets (`GROQ_API_KEY`) or the credential input in the script.
- Run `task.py` in the appropriate Python or Colab environment.

## My takeaway

I understood how system prompts, business facts, rules and conversation history can help build a more useful AI assistant. This is my first step towards developing AI agents for real-world business applications.

I keep my API credentials private and do not include them in this repository.
