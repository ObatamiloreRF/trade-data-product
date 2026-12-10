Take-Home Technical Assessment
Senior Data Product & Engineering Analyst
CHALLENGE  |  Build an AI-Enabled Trade Data Product
Estimated effort	Submission	Technology	AI tools
2–3 hours	Git repository or ZIP	Python, SQL or equivalent	Encouraged
Business Scenario
A Global Markets business receives trade information from multiple source systems. Similar business attributes are represented differently, creating consistency and consumption challenges. Build a lightweight Trade Data Product that ingests two sources, maps them into a common model, checks data quality, publishes a reusable output, and demonstrates one AI-enabled engineering improvement.
You may create small synthetic datasets using these example schemas:
Source A: Trading System	Source B: Trading Platform
Trade_ID, Book, Instrument, Quantity, Price, Currency	Transaction_Ref, Portfolio, Security, Units, Trade_Price, CCY
T001, EQ_US, AAPL, 100, 185.50, USD	TX100, EQ_UK, VOD, 500, 0.75, GBP
T002, EQ_US, MSFT, 200, 420.00, USD	TX101, EQ_US, NVDA, 50, 900.00, USD
Feel free to add a few realistic quality issues, such as nulls, duplicates, or inconsistent identifiers.
Challenge
Part A. Data Engineering  |  ~45 minutes
•	Read both datasets and map them into a common structure.
•	Standardize field names and data types; handle missing or invalid values.
•	Produce one consolidated, standardized Trade dataset.
Deliverable: Executable transformation code and standardized output.
Part B. Data Product Design  |  ~30 minutes
Define a lightweight canonical Trade model with: trade identifier, source system, book, instrument, quantity, price, currency and trade value.
•	Document source-to-target mappings.
•	Provide one consumption-ready dataset or query, such as traded value by book, or volume by currency.
Deliverable: Canonical model, mappings and one business consumption example.
Part C. AI-First Engineering  |  ~30–45 minutes
Choose one activity where AI can improve engineering speed or quality such as:
•	AI-assisted mapping: suggest source-to-model mappings and verify them.
•	AI-generated quality checks: propose and execute validation rules.
•	AI-assisted coding or testing: generate code or tests and explain your review.
Deliverable: A brief demonstration or explanation of the AI tool used, what it improved, how outputs were validated, and what you would improve with more time. A complete AI agent is not required.
Part D. Engineering Quality  |  ~20–30 minutes
•	Keep code readable and organized.
•	Include basic tests or validation checks and appropriate error handling.
•	Provide simple execution instructions and document key assumptions.
Deliverable: Working code with a concise README.

    
