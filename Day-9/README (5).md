# TechGear Rentals AI --- V4.0

## Day 9 \| Drive Ready AI Agents -- One Person Company (OPC) Initiative 2026

### Project overview

As part of my Day 9 Agentic AI workshop, I extended my TechGear Rentals AI multi-agent system into a real-world business automation prototype. My objective was to connect an intelligent rental assistant with external communication, storage and notification services while retaining human control over booking decisions.

I integrated Telegram, Google Sheets and Gmail with my existing LangGraph-based multi-agent architecture. I successfully verified automatic booking storage and email delivery through an approved rental transaction.

## What I implemented

-   Context-aware customer conversations through Telegram.
-   AI-powered rental enquiries, price calculations and booking detail collection.
-   Supervisor, Sales and Support, Marketing and Operations agents.
-   Human-in-the-loop booking approval through Telegram buttons.
-   Automatic Google Sheets booking records.
-   Local CSV fallback when Google Sheets is unavailable.
-   Automatic Gmail booking confirmations sent to the business owner.
-   Session-based conversation memory and basic duplicate booking checks.
-   Automated regression and integration tests.

## System architecture

``` mermaid
flowchart TD
    A[Telegram Customer] --> B[Telegram Bot]
    B --> C[LangGraph Supervisor]
    C --> D[Sales and Support Agent]
    C --> E[Marketing Agent]
    D --> F{Booking ready?}
    F -->|No| G[Customer response]
    F -->|Yes| H{Owner approval}
    H -->|Declined| G
    H -->|Approved| I[Operations Agent]
    I --> J[Google Sheets]
    J -->|Failure| K[Local CSV fallback]
    J -->|Success| L[Gmail owner notification]
    K --> L
    L --> G
    E --> G
    G --> A
```

## Technology stack

  Technology                      Purpose
  ------------------------------- -------------------------------------------------
  Python 3.12                     Application development
  LangGraph                       Multi-agent orchestration and approval workflow
  LangChain                       Agent and tool integration
  Groq -- openai/gpt-oss-120b     Language model and structured reasoning
  ChromaDB                        FAQ retrieval
  Pydantic                        Structured booking validation
  python-telegram-bot             Telegram interface
  Google Sheets API and gspread   Booking storage
  Gmail SMTP with STARTTLS        Owner email notifications
  CSV                             Local fallback storage
  unittest and unittest.mock      Automated testing
  python-dotenv                   Environment configuration

## Agent responsibilities

  ------------------------------------------------------------------------------------------------------------
  Agent                               Responsibility
  ----------------------------------- ------------------------------------------------------------------------
  Supervisor                          Routes requests to the appropriate agent

  Sales and Support                   Handles enquiries, pricing, FAQs and booking details

  Marketing                           Generates promotional content

  Operations                          Processes approved bookings, stores records and triggers notifications
  ------------------------------------------------------------------------------------------------------------

## Rental catalogue

  Product       Daily rental price (INR)
  ----------- --------------------------
  Camera                             800
  PS5                              1,000
  iPhone                           1,200
  Laptop                             700
  Drone                            1,500
  Projector                          600
  Speaker                            400

The total rental cost is calculated as daily price × duration × quantity. These are prototype catalogue prices.

## Booking workflow

1.  The customer sends a rental request through Telegram.
2.  My AI system extracts the customer name, product, duration and quantity.
3.  The Sales Agent collects missing details and calculates the total cost.
4.  The workflow pauses and sends an approval request to the owner.
5.  The owner approves or declines the booking.
6.  Approved bookings are stored in Google Sheets, with CSV fallback on failure.
7.  The system attempts to send a booking confirmation email to the owner.
8.  The customer receives a Telegram confirmation.

Email failure does not invalidate a successfully stored booking.

## Project structure

``` text
TechGearRentals-Day9/
├── app.py
├── agents.py
├── team.py
├── tools.py
├── bot.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── tests/
│   ├── test_v3.py
│   └── test_day9.py
├── test_report.txt
├── data/                 # Local runtime data
├── .env                  # Private configuration
└── credentials.json      # Private Google service account credentials
```

This shows the main application files, not every file in my development folder.

## Setup and execution

I developed and tested this project using Windows PowerShell and Python 3.12. My local project is located at `D:\Users\DELL\TechGearRentals-Day9`.

For a fresh installation, create a virtual environment and install the project dependencies:

``` powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

For my existing environment, I reuse the activated virtual environment instead of reinstalling packages.

Configure a local `.env` file using these variables:

``` dotenv
GROQ_API_KEY=
TELEGRAM_BOT_TOKEN=
OWNER_CHAT_ID=
SHEET_ID=
GMAIL_ADDRESS=
GMAIL_APP_PASSWORD=
OWNER_EMAIL=
```

Create a Telegram bot using BotFather, configure the owner's Telegram ID, enable the Google Sheets and Drive APIs, and share the target spreadsheet with the Google service account as an editor. Store the service account JSON locally as `credentials.json`. Configure Gmail using two-step verification and a Google-generated app password.

Run the Telegram bot:

``` powershell
cd "D:\Users\DELL\TechGearRentals-Day9"
python -u bot.py
```

### Telegram commands

  Command    Purpose
  ---------- ----------------------------------
  `/start`   Start the assistant
  `/menu`    Display the rental catalogue
  `/myid`    Display the Telegram chat ID
  `/help`    Show available commands
  `/new`     Start a new conversation session

## Testing and validation

I verified the Telegram approval workflow, Google Sheets booking storage and Gmail email delivery using the running application. I also executed the automated test suites.

  ------------------------------------------------------------------------------------
  Test suite                          Result
  ----------------------------------- ------------------------------------------------
  Day 8 regression tests              13/13 passed

  Day 9 integration tests             11/11 passed

  Current-version tests               24/24 passed

  Legacy test_graph.py                Import error: obsolete show_catalog dependency
  ------------------------------------------------------------------------------------

The original full discovery run reported 25 entries with one legacy import error. The current-version tests passed, but a clean full-suite rerun after archiving or updating the legacy test has not yet been confirmed.

The new tests use mocks for external services, including simulated Sheets failure, email delivery, duplicate checks and approval enforcement. The simulated Sheets failure warning is expected.

To run the current-version suites separately:

``` powershell
python -m unittest discover -s tests -p test_v3.py -v
python -m unittest discover -s tests -p test_day9.py -v
```

After resolving or archiving the incompatible legacy test, generate the complete test report:

``` powershell
cmd /c "python -m unittest discover -s tests -v 2>&1" | Tee-Object -FilePath test_report.txt
```

## Security and reliability

I kept API keys, Telegram tokens, Gmail app passwords and Google service account credentials outside the public source code. These files and local runtime data must not be committed to GitHub. Any previously exposed credentials should be revoked and replaced.

The system requires owner approval before booking storage and restricts Telegram approval callbacks to the configured owner. Google Sheets failures trigger CSV fallback, and email failures are logged without reversing successful bookings.

## Current limitations and future improvements

-   Conversation memory and pending approvals are stored in memory and do not survive a restart.
-   Duplicate prevention is basic and does not guarantee exactly-once processing across storage systems.
-   Automatic email retries and reconciliation of CSV records with Google Sheets are not implemented.
-   Emails are sent to the owner, not directly to customers.
-   Live inventory availability, payments and delivery tracking are not implemented.
-   Marketing authorization and production-grade security require further work.
-   The legacy test suite requires migration to the current architecture.

## My learning outcomes

Through this implementation, I learned how to connect an AI agent system with external APIs, handle asynchronous Telegram interactions, implement human approval, manage service account authentication, configure secure SMTP connections and design fallback mechanisms.

I also gained practical experience troubleshooting Google Sheets permissions, Gmail authentication and automated test compatibility. This helped me understand the difference between a conversational AI prototype and a business workflow that can perform real external actions.

## Conclusion

Day 9 represents an important milestone in my One Person Company initiative. I transformed my existing rental assistant into a connected multi-agent business automation prototype capable of handling customer interactions, collecting booking information, requesting human approval, recording transactions and sending automated notifications.

My next objective is to improve reliability, persistent state management, security and production readiness.
