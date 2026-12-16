# Smart Price History & Product Analysis Platform

## Proof of Concept (PoC) -- Complete Project Documentation

**Document version:** 1.0\
**Status:** Proposed / Ready for implementation\
**Project type:** Full-stack web application with data analytics and
machine-learning extensions\
**Primary backend:** Python Flask\
**Primary database:** SQLite for local development; PostgreSQL for
hosted deployment

------------------------------------------------------------------------

# 1. Executive Summary

The **Smart Price History & Product Analysis Platform** is a web
application that records product prices over time and turns those
records into useful buying information.

A user can search for a product, open its details page, inspect
historical prices, compare available sellers, and see simple analytics
such as the lowest recorded price, highest recorded price, average
price, and percentage change. The system can also flag a price that
appears to be marketed as a large discount even though the recorded
historical price does not support that claim.

The first Proof of Concept (PoC) will use a controlled and reliable data
source: manually entered prices, CSV imports, or an approved
product-data API. This is deliberate. A price-history system is only as
trustworthy as its source data. Unapproved scraping, guessed prices, and
fabricated history would make the charts look convincing while making
the product useless.

The PoC will be a working, hostable application, not a production-scale
shopping platform. It will include a Flask backend, a relational
database, a browser-based interface, price-history charts, basic
analytics, tests, documentation, and a public deployment.

Machine learning will be introduced only after enough valid historical
observations exist. The first model will be a simple Scikit-learn
baseline. TensorFlow/Keras forecasting is an optional later experiment.
PyTorch is not required for the PoC.

## 1.1 Core value proposition

> Help users understand whether a product's current price is genuinely
> attractive by showing its recorded price history and explaining the
> trend.

## 1.2 What the PoC must prove

1.  A user can find and view a product.
2.  The application can store dated price observations.
3.  The application can display a meaningful historical price chart.
4.  The application can calculate reliable summary statistics.
5.  The application can identify suspicious discount claims using
    transparent rules.
6.  The application can expose its functionality through a documented
    Flask API.
7.  The application can be tested and deployed online.
8.  The project can be explained clearly in a technical interview.

------------------------------------------------------------------------

# 2. Goals, Non-Goals, and Success Criteria

## 2.1 Goals

-   Build a usable web application with a clean interface.
-   Implement a maintainable Flask backend.
-   Store products, sellers, and price observations in a relational
    database.
-   Support product search and filtering.
-   Show historical price movement in a chart.
-   Calculate minimum, maximum, average, and percentage price changes.
-   Compare prices across sellers when data is available.
-   Implement a transparent rule-based discount analyser.
-   Import historical observations from CSV.
-   Add automated tests for important backend behaviour.
-   Publish source code on GitHub.
-   Deploy a working demo with a hosted database.

## 2.2 Non-goals for the first PoC

These features are explicitly outside the initial scope:

-   Automatically tracking every product on Amazon, Flipkart, or other
    marketplaces.
-   Circumventing CAPTCHA, bot protection, login restrictions, or
    website terms.
-   Processing real payments or placing orders.
-   Browser extensions or mobile applications.
-   User-to-user social features.
-   Large-scale distributed crawling.
-   Guaranteed future-price predictions.
-   Production-grade recommendation personalisation.
-   Training a deep-learning model without adequate data.

These may be considered later, subject to data access, legal
permissions, time, and actual user value.

## 2.3 PoC completion criteria

The PoC is complete when:

-   The application runs locally using documented setup instructions.
-   A user can browse, search, and open product details.
-   At least one product has multiple dated price observations.
-   A chart displays those observations in chronological order.
-   Summary statistics match the underlying database records.
-   The discount analyser produces explainable results.
-   CSV import validates input and reports invalid rows.
-   API and core service tests pass.
-   The deployed application is reachable through a public URL.
-   The GitHub repository contains a README, setup guide, screenshots,
    and environment-variable example.
-   No passwords, API keys, or production secrets are committed.

------------------------------------------------------------------------

# 3. Users and Main Use Cases

## 3.1 Primary user: shopper

The shopper wants to understand whether the current price is reasonable.

Typical journey:

1.  Open the home page.
2.  Search for a product, for example, "wireless mouse".
3.  Select a matching product.
4.  View the current recorded price and seller.
5.  Inspect the historical price chart.
6.  Review the lowest, highest, and average recorded prices.
7.  Read the discount analysis.
8.  Decide whether to buy now or continue monitoring.

## 3.2 Secondary user: project administrator

The administrator maintains the PoC dataset.

Typical journey:

1.  Open the protected admin area.
2.  Add or edit a product.
3.  Add a seller.
4.  Record a new price observation.
5.  Import a CSV containing multiple observations.
6.  Correct invalid or duplicate data.
7.  Review product and data coverage.

For the PoC, admin access can be restricted to a single configured
account. A complex multi-role system is unnecessary.

------------------------------------------------------------------------

# 4. Scope and Feature Priorities

  -----------------------------------------------------------------------
  Feature                 PoC priority            Description
  ----------------------- ----------------------- -----------------------
  Product catalogue       Must have               Create and display
                                                  products

  Product search          Must have               Search by product name
                                                  and category

  Seller catalogue        Must have               Store seller
                                                  information

  Price observations      Must have               Save dated product
                                                  prices

  Price-history chart     Must have               Plot historical
                                                  observations

  Price statistics        Must have               Lowest, highest,
                                                  average, latest

  Discount analyser       Must have               Explain discount claims
                                                  using historical data

  CSV import              Must have               Load structured
                                                  historical observations

  Admin data entry        Must have               Maintain the dataset

  REST API                Must have               Expose product and
                                                  price functionality

  Deployment              Must have               Publish a working demo

  User accounts           Optional                Save products for
                                                  individual users

  Price alerts            Later                   Notify users when a
                                                  price crosses a
                                                  threshold

  ML price prediction     Later                   Experiment with
                                                  forecasting

  Product recommendations Later                   Suggest related or
                                                  cheaper products

  TensorFlow LSTM         Advanced                Compare deep-learning
                                                  forecasting

  PyTorch                 Not required            Only add if a genuine
                                                  experiment needs it
  -----------------------------------------------------------------------

**Scope rule:** Finish the Must-have features before beginning advanced
ML. A functioning application with trustworthy data is more valuable
than a half-built application containing several fashionable libraries.

------------------------------------------------------------------------

# 5. Technology Stack and Why It Is Used

## 5.1 Recommended stack

  -----------------------------------------------------------------------
  Layer                   Technology              Responsibility
  ----------------------- ----------------------- -----------------------
  Frontend                HTML5                   Page structure

  Styling                 CSS3 / Bootstrap        Layout and responsive
                                                  design

  Browser logic           JavaScript              Search interactions and
                                                  API calls

  Charts                  Chart.js                Price-history
                                                  visualisation

  Backend                 Python Flask            HTTP routes and
                                                  application logic

  API                     Flask Blueprints / JSON Organised REST
                                                  endpoints

  ORM                     Flask-SQLAlchemy        Work with database
                                                  records as Python
                                                  objects

  Migrations              Flask-Migrate           Version database schema
                                                  changes

  Validation              Marshmallow or explicit Validate incoming data
                          validators              

  Database (local)        SQLite                  Simple local
                                                  development

  Database (hosted)       PostgreSQL              Persistent hosted
                                                  relational database

  Data analysis           Pandas                  Clean, inspect, and
                                                  aggregate price data

  Numerical operations    NumPy                   Numerical calculations

  Machine learning        Scikit-learn            Baseline regression and
                                                  evaluation

  Deep learning           TensorFlow / Keras      Later time-series
  (optional)                                      experiment

  Testing                 Pytest                  Automated tests

  API testing             Flask test client /     Verify API behaviour
                          Postman                 

  Version control         Git and GitHub          Source history and
                                                  collaboration

  Hosting                 Render or a similar     Run the Flask
                          Python host             application

  Database hosting        Managed PostgreSQL      Store deployed data
  -----------------------------------------------------------------------

## 5.2 Where the requested AI/ML libraries fit

The libraries should have distinct responsibilities:

### NumPy

Used for numerical arrays and mathematical operations. Pandas and
Scikit-learn already depend on NumPy in common workflows, so it may be
used indirectly as well as explicitly.

### Pandas

Used to load CSV files, clean price observations, group data by product
or seller, and calculate time-based summaries.

### Scikit-learn

Used for the first forecasting experiment. A simple regression model
provides a baseline that can be evaluated against a naive prediction.

### TensorFlow and Keras

Keras is a high-level deep-learning API. It can run on a TensorFlow
backend. Later, an LSTM model can be tested on sufficiently long and
consistent time series.

### PyTorch

A separate deep-learning framework. It is not needed alongside
TensorFlow for the initial application. It can be used later for a
controlled model comparison, but adding it just to list it on a resume
would be technology collecting, not engineering.

**Important:** Do not claim that the application uses TensorFlow, Keras,
or PyTorch until a working model has actually been implemented,
evaluated, and integrated.

------------------------------------------------------------------------

# 6. System Architecture

## 6.1 High-level architecture

``` text
                 USER'S BROWSER
                       |
                       | HTTP / HTTPS
                       v
              HTML + CSS + JavaScript
                 Chart.js visualisation
                       |
                       | REST API requests
                       v
                 FLASK APPLICATION
              /          |           \
             /           |            \
       Product API   Price API      Admin API
             \           |            /
              \          |           /
                 SERVICE LAYER
          Search / Analytics / Validation
                       |
             ---------------------
             |                   |
             v                   v
       SQLAlchemy ORM       Data / ML module
             |              Pandas / NumPy
             v              Scikit-learn later
        PostgreSQL
        (SQLite locally)
```

## 6.2 What each layer means

-   **Frontend:** The part users see and interact with.
-   **API layer:** Receives requests and returns data in JSON format.
-   **Service layer:** Contains the actual business rules, such as
    calculating price statistics.
-   **ORM:** Maps Python classes to database tables.
-   **Database:** Stores products, sellers, and observations
    persistently.
-   **Analytics/ML layer:** Processes historical data and produces
    analysis.

Separating these responsibilities makes the project easier to test and
change. For example, the discount calculation can be tested without
opening a browser.

## 6.3 Request lifecycle example

When a user opens a product page:

1.  The browser requests `/api/v1/products/12`.
2.  Flask matches the request to the product route.
3.  The route calls the product service.
4.  SQLAlchemy retrieves the product from PostgreSQL.
5.  The service retrieves its price observations.
6.  Analytics functions calculate summary values.
7.  Flask returns a JSON response.
8.  JavaScript renders the product details and chart.

------------------------------------------------------------------------

# 7. Database Design

Use a relational database because products, sellers, and price
observations have clear relationships.

## 7.1 Entity relationship overview

``` text
PRODUCTS 1 -------- MANY PRICE_OBSERVATIONS
SELLERS  1 -------- MANY PRICE_OBSERVATIONS

PRODUCTS 1 -------- MANY WATCHLIST_ITEMS (later)
USERS    1 -------- MANY WATCHLIST_ITEMS (later)
```

A product can have many observations over time. A seller can record
prices for many products. Each observation connects one product to one
seller.

## 7.2 Products table

  Column        Type                   Purpose
  ------------- ---------------------- ----------------------------
  id            Integer, primary key   Unique product identifier
  name          String                 Product name
  description   Text, nullable         Product details
  category      String                 Product category
  brand         String, nullable       Brand name
  image_url     String, nullable       Product image URL
  created_at    DateTime               Creation timestamp
  updated_at    DateTime               Last update timestamp
  is_active     Boolean                Whether product is visible

## 7.3 Sellers table

  Column        Type                   Purpose
  ------------- ---------------------- ----------------------------
  id            Integer, primary key   Unique seller identifier
  name          String                 Seller or marketplace name
  website_url   String, nullable       Seller website
  created_at    DateTime               Creation timestamp
  is_active     Boolean                Whether seller is active

## 7.4 Price observations table

  Column             Type                        Purpose
  ------------------ --------------------------- -----------------------------------
  id                 Integer, primary key        Unique observation identifier
  product_id         Foreign key                 Product being tracked
  seller_id          Foreign key                 Seller providing the price
  price              Numeric/Decimal             Observed selling price
  mrp                Numeric/Decimal, nullable   Listed maximum retail price
  currency           String                      Currency code, initially INR
  availability       String, nullable            In stock / out of stock / unknown
  source_type        String                      Manual / CSV / approved API
  source_reference   String, nullable            Source record or URL
  observed_at        DateTime                    When the price was observed
  created_at         DateTime                    When the record was stored

### Important database rules

-   Price must be greater than zero.
-   MRP, when supplied, must be greater than or equal to zero.
-   Product and seller references must exist.
-   Store prices as decimal values, not binary floating-point values.
-   Store timestamps consistently in UTC; display them in the user's
    local timezone.
-   Do not silently overwrite historical observations.
-   Avoid duplicate imports using a suitable duplicate check, such as
    product, seller, price, and observation timestamp.
-   Keep the source type so the application can explain where a price
    came from.

## 7.5 Later tables

Add these only when their features are implemented:

**users** - id - name - email - password_hash - created_at

**watchlist_items** - id - user_id - product_id - target_price -
created_at

**price_alerts** - id - user_id - product_id - target_price -
is_active - created_at - triggered_at

Do not build unused tables merely because they look impressive in an ER
diagram.

------------------------------------------------------------------------

# 8. Functional Requirements

## FR-01: Product catalogue

The application shall allow the administrator to create, edit, view, and
deactivate products.

A product shall have a name and category. Optional information may
include brand, description, and image URL.

## FR-02: Product search

The application shall allow users to search products by name.

Search shall: - Ignore leading and trailing whitespace. - Be
case-insensitive. - Return an empty result list when there are no
matches. - Support pagination when the catalogue grows. - Avoid
constructing SQL queries through unsafe string concatenation.

## FR-03: Seller catalogue

The application shall store seller names and optional website URLs. A
seller may be deactivated without deleting historical observations.

## FR-04: Price recording

The administrator shall be able to record a price for a product and
seller.

Each observation shall preserve: - Product - Seller - Price - Optional
MRP - Currency - Availability - Observation date and time - Data source

## FR-05: Price history

The product detail page shall show observations in chronological order.

The chart shall: - Display date on the horizontal axis. - Display price
on the vertical axis. - Identify the selected seller or clearly
distinguish sellers. - Handle missing data without inventing points. -
Show a useful empty state when history is unavailable.

## FR-06: Price analytics

For a selected product and seller, calculate:

-   Latest recorded price
-   Lowest recorded price
-   Highest recorded price
-   Average recorded price
-   Number of observations
-   Change from the previous observation
-   Percentage change from the previous observation

For two prices:

`percentage_change = ((new_price - old_price) / old_price) * 100`

If the previous price is zero or missing, percentage change must be
reported as unavailable rather than causing division by zero.

## FR-07: Discount analysis

The system shall compare a claimed MRP and current selling price with
recorded historical prices.

It shall produce an explanation, not an unsupported accusation.

Example:

-   Listed MRP: ₹5,000
-   Current price: ₹2,499
-   Lowest recorded price: ₹2,450
-   Historical average: ₹2,520

Possible result:

"The current price is close to the recorded historical average. The
listed MRP discount is large, but the available history does not show
that the current price is unusually low."

The result must disclose the number of observations and the history
period used.

## FR-08: CSV import

The administrator shall be able to upload a CSV file containing price
observations.

The importer shall: - Check required column names. - Parse dates and
numeric values. - Reject invalid prices. - Check that referenced
products and sellers exist. - Identify duplicate rows. - Report
successful and rejected row counts. - Provide row-level error
messages. - Avoid partially importing a file without reporting what
happened.

## FR-09: Admin access

The data-entry endpoints shall be protected. For the PoC, a simple admin
login is sufficient.

Public users must not be able to create, edit, or delete catalogue
records or observations.

## FR-10: Error handling

The API shall return consistent error responses for invalid input,
missing resources, unauthorised requests, and server errors.

------------------------------------------------------------------------

# 9. Discount Analysis Logic

The first version should be rule-based rather than marketed as AI.

## 9.1 Why rule-based analysis first?

A rule-based system is deterministic: the same input produces the same
output. It is easy to explain, test, and debug.

A machine-learning model should only be used when it provides a
measurable improvement over a simple baseline.

## 9.2 Suggested analysis

Inputs: - Current selling price - Claimed MRP, if available - Historical
observations for the same product and seller - Observation count -
History time range

Calculations:

`claimed_discount_percent = ((MRP - current_price) / MRP) * 100`

`historical_average = mean(historical_prices)`

`historical_low = min(historical_prices)`

`difference_from_average_percent = ((current_price - historical_average) / historical_average) * 100`

## 9.3 Example interpretation rules

These are initial PoC rules and should be labelled as heuristics, not
universal truths.

1.  If there are fewer than five observations, show "Insufficient
    history".
2.  If the current price is at or near the historical low, show "Near
    recorded low".
3.  If the current price is close to the historical average, show "Near
    historical average".
4.  If the current price is materially above the historical average,
    show "Above historical average".
5.  If MRP is available, show the claimed discount separately from the
    historical comparison.

Do not call a discount "fake" solely because the current price is close
to the historical average. The MRP itself may be inaccurate, and the
stored history may be incomplete.

## 9.4 Explainable result example

``` json
{
  "status": "near_historical_average",
  "message": "The current price is close to the recorded historical average.",
  "current_price": 2499.0,
  "historical_average": 2520.0,
  "historical_low": 2450.0,
  "observation_count": 18,
  "history_days": 90
}
```

------------------------------------------------------------------------

# 10. Machine Learning Plan

Machine learning is a later milestone, not a prerequisite for the first
working demo.

## 10.1 Problem definition

Predict a future product price from historical price observations.

This is a time-series forecasting problem. A time series is a sequence
of measurements recorded over time.

## 10.2 Data requirements

Before training a model: - Collect a sufficient number of observations
for the same product and seller. - Use consistent observation intervals
where possible. - Identify missing dates and irregular sampling. - Keep
training and testing periods separate. - Avoid mixing different sellers
without explicitly modelling seller identity. - Record data provenance.

A model cannot learn a meaningful daily trend from three manually
entered prices. It can, however, demonstrate a pipeline on a sample
dataset if the limitations are clearly stated.

## 10.3 First baseline: naive forecasting

A useful baseline is to predict that the next price will equal the
latest observed price.

This sounds almost too simple, which is exactly why it is useful: more
complex models must beat it.

## 10.4 Second baseline: Scikit-learn regression

Possible features: - Time index - Day of week - Month - Previous price -
Rolling average - Previous price changes

Possible model: - Linear Regression - Random Forest Regressor

Evaluate using: - MAE (Mean Absolute Error): average absolute prediction
error in currency units. - RMSE (Root Mean Squared Error): gives larger
errors more weight. - MAPE (Mean Absolute Percentage Error): percentage
error, but problematic when actual values are zero or near zero.

Use a time-based split. Do not randomly shuffle time-series observations
because that can leak future information into training.

## 10.5 TensorFlow/Keras experiment

Only after a sufficiently large and regular dataset exists:

-   Prepare fixed-length historical sequences.
-   Scale numerical features using training data only.
-   Train a small LSTM model.
-   Compare its MAE/RMSE with the naive and Scikit-learn baselines.
-   Save the model and preprocessing configuration.
-   Document the test period and limitations.

LSTM means Long Short-Term Memory. It is a recurrent neural network
architecture designed to learn patterns across sequences. It is not
automatically better than simpler regression models.

## 10.6 PyTorch

PyTorch is optional. If used, implement a comparable experiment and
report the same evaluation metrics. Do not maintain two deep-learning
stacks in the core application without a clear reason.

## 10.7 How predictions should appear

Predictions must be labelled as estimates, include the forecast horizon,
and show model limitations.

Do not display "Buy now" or "Wait" as guaranteed financial or commercial
advice. A safer output is:

"Estimated price for the next 7 days: ₹X--₹Y. This estimate is based on
limited historical observations and may be inaccurate."

If the model is not sufficiently accurate, do not show predictions to
users.

------------------------------------------------------------------------

# 11. API Design

Use a versioned API prefix: `/api/v1`.

## 11.1 Public endpoints

  Method   Endpoint                                    Purpose
  -------- ------------------------------------------- -------------------
  GET      `/api/v1/health`                            Health check
  GET      `/api/v1/products`                          List products
  GET      `/api/v1/products?search=mouse`             Search products
  GET      `/api/v1/products/<id>`                     Product details
  GET      `/api/v1/products/<id>/prices`              Price history
  GET      `/api/v1/products/<id>/analytics`           Price statistics
  GET      `/api/v1/products/<id>/discount-analysis`   Discount analysis
  GET      `/api/v1/sellers`                           List sellers

## 11.2 Admin endpoints

  -------------------------------------------------------------------------------
  Method                  Endpoint                        Purpose
  ----------------------- ------------------------------- -----------------------
  POST                    `/api/v1/admin/login`           Admin login

  POST                    `/api/v1/admin/products`        Create product

  PATCH                   `/api/v1/admin/products/<id>`   Update product

  POST                    `/api/v1/admin/sellers`         Create seller

  POST                    `/api/v1/admin/prices`          Record price

  POST                    `/api/v1/admin/prices/import`   Import CSV

  DELETE                  `/api/v1/admin/prices/<id>`     Remove an erroneous
                                                          observation
  -------------------------------------------------------------------------------

## 11.3 Example product response

``` json
{
  "id": 12,
  "name": "Wireless Mouse",
  "brand": "Example Brand",
  "category": "Computer Accessories",
  "image_url": null
}
```

## 11.4 Example price history response

``` json
{
  "product_id": 12,
  "seller_id": 2,
  "currency": "INR",
  "observations": [
    {
      "price": 799.00,
      "observed_at": "2026-01-01T10:00:00Z"
    },
    {
      "price": 749.00,
      "observed_at": "2026-01-08T10:00:00Z"
    }
  ]
}
```

## 11.5 API conventions

-   Use `200` for successful reads and updates.
-   Use `201` for successful creation.
-   Use `400` for invalid input.
-   Use `401` for unauthenticated requests.
-   Use `403` for authenticated users without permission.
-   Use `404` for missing resources.
-   Use `409` for conflicts such as duplicate records.
-   Use `500` only for unexpected server errors.
-   Return JSON consistently.
-   Validate all user-supplied values on the server.
-   Do not expose stack traces or secrets in public error responses.

------------------------------------------------------------------------

# 12. User Interface Plan

## 12.1 Pages

### A. Home page

Elements: - Project logo and navigation - Search bar - Short explanation
of the platform - Recently added products - Products with recently
updated prices - Footer with data-source disclaimer

### B. Search results page

Elements: - Search query - Matching products - Product image - Product
name and category - Latest recorded price - Seller name - Link to
product details - Empty state for no matches

### C. Product details page

Elements: - Product name, brand, and image - Latest recorded price -
Seller selector - Price-history chart - Lowest recorded price - Highest
recorded price - Historical average - Percentage change - Discount
analysis explanation - Data freshness timestamp

### D. Admin login page

Elements: - Username/email - Password - Validation and error messages

### E. Admin dashboard

Elements: - Product count - Seller count - Observation count - Add
product form - Add seller form - Record price form - CSV import
section - Recent data-entry activity

## 12.2 UI design principles

-   Responsive layout for desktop and mobile.
-   Clear typography and readable chart labels.
-   Avoid cluttering the product page with every possible statistic.
-   Distinguish current price from historical values.
-   Show when data was last updated.
-   Always provide an empty state when data is unavailable.
-   Do not imply that a price is live if it is only a stored
    observation.

------------------------------------------------------------------------

# 13. Data Collection Strategy

This is one of the most important parts of the project.

## 13.1 PoC data sources

Use one or more of:

1.  Manual admin entry.
2.  CSV files created from permitted datasets.
3.  An official or approved product-data API.
4.  A marketplace or seller integration where written terms permit the
    intended use.

## 13.2 Automated scraping warning

Do not assume that publicly visible product pages can be scraped freely.
Review the website's terms, robots policy, rate limits, and applicable
law. Do not bypass authentication, CAPTCHAs, or technical restrictions.

The first version does not need automatic scraping. A reliable
manual/CSV pipeline is enough to prove the application architecture and
analytics.

## 13.3 Sample CSV format

``` csv
product_name,seller_name,price,mrp,currency,availability,observed_at
Wireless Mouse,Demo Store,799,999,INR,in_stock,2026-01-01T10:00:00Z
Wireless Mouse,Demo Store,749,999,INR,in_stock,2026-01-08T10:00:00Z
Wireless Mouse,Demo Store,699,999,INR,in_stock,2026-01-15T10:00:00Z
```

The importer must map product and seller names to existing records or
clearly report that they are missing. It must not silently create
ambiguous duplicate products.

------------------------------------------------------------------------

# 14. Project Folder Structure

Start with a modular Flask application rather than placing the entire
project in one `app.py` file.

``` text
smart-price-history/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── product.py
│   │   ├── seller.py
│   │   └── price_observation.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── health.py
│   │   ├── products.py
│   │   ├── sellers.py
│   │   └── admin.py
│   │
│   ├── services/
│   │   ├── product_service.py
│   │   ├── price_service.py
│   │   ├── analytics_service.py
│   │   └── discount_service.py
│   │
│   ├── schemas/
│   │   └── price_schema.py
│   │
│   ├── analytics/
│   │   ├── csv_importer.py
│   │   └── data_cleaning.py
│   │
│   ├── ml/
│   │   ├── baseline.py
│   │   ├── train_model.py
│   │   ├── evaluate_model.py
│   │   └── predict.py
│   │
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── search.html
│   │   ├── product_detail.html
│   │   ├── admin_login.html
│   │   └── admin_dashboard.html
│   │
│   └── static/
│       ├── css/
│       │   └── styles.css
│       ├── js/
│       │   ├── search.js
│       │   └── product_chart.js
│       └── images/
│
├── migrations/
├── tests/
│   ├── conftest.py
│   ├── test_products.py
│   ├── test_prices.py
│   ├── test_analytics.py
│   ├── test_discount_analysis.py
│   └── test_csv_import.py
│
├── data/
│   ├── sample_prices.csv
│   └── README.md
│
├── notebooks/
│   └── price_analysis_experiment.ipynb
│
├── instance/
│   └── .gitkeep
│
├── .env.example
├── .gitignore
├── requirements.txt
├── run.py
├── README.md
└── LICENSE
```

The `ml/` directory can initially contain only a baseline or remain a
planned extension. Do not create empty modules and claim the features
are implemented.

------------------------------------------------------------------------

# 15. Development Setup

## 15.1 Prerequisites

Install: - Python 3.11 or a compatible supported version. - Git. - A
code editor such as VS Code. - A browser. - Optional: Postman for API
testing.

## 15.2 Create the repository

``` bash
mkdir smart-price-history
cd smart-price-history
git init
```

Create and activate a virtual environment:

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows:

``` powershell
.venv\Scripts\activate
```

A virtual environment isolates this project's Python dependencies from
other projects.

## 15.3 Install initial dependencies

A starting `requirements.txt` may contain:

``` text
Flask
Flask-SQLAlchemy
Flask-Migrate
python-dotenv
psycopg[binary]
pandas
numpy
scikit-learn
pytest
gunicorn
```

Add authentication, validation, charting, or TensorFlow dependencies
when their corresponding features are actually implemented. Pin tested
versions before deployment.

Install:

``` bash
pip install -r requirements.txt
```

## 15.4 Environment variables

Create `.env` locally. Keep it out of Git.

Example `.env.example`:

``` env
FLASK_ENV=development
SECRET_KEY=replace-with-a-local-secret
DATABASE_URL=sqlite:///price_history.db
ADMIN_USERNAME=admin
ADMIN_PASSWORD_HASH=replace-with-a-password-hash
```

The example file is safe to commit because it contains placeholders.
Never commit the real `.env` file or production credentials.

------------------------------------------------------------------------

# 16. Implementation Roadmap: Start to Hosted Demo

The project should be built in milestones. Each milestone has a clear
deliverable and a definition of done.

## Milestone 0 --- Product definition and design

**Tasks** - Confirm the project name and core use case. - Freeze the PoC
feature list. - Draw the architecture. - Finalise the database
relationships. - Sketch the home, search, product, and admin pages. -
Create GitHub repository.

**Deliverables** - This project document. - Architecture diagram. -
Database design. - Initial UI wireframes. - GitHub repository.

**Done when** The project scope is clear enough to begin implementation
without repeatedly changing the core idea.

## Milestone 1 --- Flask foundation

**Tasks** - Create virtual environment. - Install dependencies. - Create
application factory. - Add configuration. - Add health endpoint. - Add
database connection. - Add first test.

**Deliverables** - Flask app starts locally. - `/api/v1/health` returns
success. - Database can be connected.

**Done when** The app starts from the documented command and its health
test passes.

## Milestone 2 --- Database models and migrations

**Tasks** - Create Product model. - Create Seller model. - Create
PriceObservation model. - Define foreign keys and relationships. - Add
validation constraints. - Initialise Flask-Migrate. - Create and apply
first migration.

**Deliverables** - Database schema. - Migration files. - Model tests.

**Done when** A product, seller, and price observation can be stored and
retrieved correctly.

## Milestone 3 --- Product and seller APIs

**Tasks** - Build product list endpoint. - Build product details
endpoint. - Build product search. - Build seller list endpoint. - Add
admin create/update endpoints. - Add input validation and consistent
errors.

**Deliverables** - Working product and seller APIs. - API test
collection or documented curl examples.

**Done when** Valid requests succeed and invalid requests return correct
status codes and error messages.

## Milestone 4 --- Price observation APIs

**Tasks** - Record a price. - Retrieve observations by product. - Filter
observations by seller. - Sort observations chronologically. - Validate
price, currency, and timestamp. - Handle duplicate records.

**Deliverables** - Price recording endpoint. - Price history endpoint. -
Tests for invalid and duplicate observations.

**Done when** A product can have multiple dated observations and the API
returns them in the correct order.

## Milestone 5 --- Analytics and discount analysis

**Tasks** - Calculate latest, minimum, maximum, and average price. -
Calculate price changes. - Implement minimum-history requirements. -
Implement explainable discount rules. - Add analytics endpoint. - Test
edge cases.

**Deliverables** - Analytics service. - Discount analysis service. - API
responses with explanation and history coverage.

**Done when** Calculations match known test data and insufficient
history is handled honestly.

## Milestone 6 --- Frontend

**Tasks** - Create shared page layout. - Build home page. - Build search
interface. - Build product detail page. - Integrate Chart.js. - Connect
frontend to Flask API. - Add loading, error, and empty states. - Make
pages responsive.

**Deliverables** - Usable browser interface. - Product search and detail
flow. - Historical chart.

**Done when** A user can complete the primary shopper journey without
using Postman or manually calling the API.

## Milestone 7 --- Admin tools and CSV import

**Tasks** - Implement admin authentication. - Protect write endpoints. -
Build admin dashboard. - Add product and seller forms. - Add price-entry
form. - Implement CSV validation and import report.

**Deliverables** - Protected admin area. - Manual price entry. - CSV
import with row-level errors.

**Done when** A non-admin user cannot modify data and an administrator
can safely add a small dataset.

## Milestone 8 --- Testing and security review

**Tasks** - Test all public endpoints. - Test admin authorisation. -
Test malformed input. - Test missing products and sellers. - Test empty
and duplicate CSV rows. - Test price calculations. - Test responsive
pages. - Check secrets and debug settings. - Check database migration
from a clean state.

**Deliverables** - Automated test suite. - Manual QA checklist. - Known
limitations list.

**Done when** Core tests pass and no known critical issue blocks the
demo.

## Milestone 9 --- GitHub and deployment

**Tasks** - Clean repository. - Add README. - Add screenshots. - Add
`.gitignore`. - Add `.env.example`. - Push source code to GitHub. -
Provision hosted PostgreSQL. - Configure deployment environment
variables. - Deploy Flask application. - Run database migrations. - Add
sample data. - Verify deployed pages and API.

**Deliverables** - Public GitHub repository. - Public hosted application
URL. - Hosted database. - Setup and deployment instructions.

**Done when** A person using a different computer can open the demo URL
and use the core features.

## Milestone 10 --- ML experiment (after the PoC)

**Tasks** - Collect and inspect adequate data. - Build naive baseline. -
Build Scikit-learn regression model. - Use time-based train/test
split. - Evaluate MAE and RMSE. - Compare model with baseline. - Only
then consider TensorFlow/Keras LSTM. - Document whether the model is
useful.

**Deliverables** - Reproducible notebook or training script. -
Evaluation report. - Model artefact, if the model is worth deploying.

**Done when** The model's performance is measured against a baseline and
its limitations are documented.

------------------------------------------------------------------------

# 17. Testing Strategy

Testing is not just checking whether the home page opens. It means
verifying that the system behaves correctly for valid, invalid, and
unusual inputs.

## 17.1 Unit tests

Test individual functions:

-   Percentage change calculation.
-   Average price calculation.
-   Lowest and highest price.
-   Discount analysis rules.
-   CSV row validation.

## 17.2 API tests

Test: - Product list. - Product search. - Product details. - Price
history. - Analytics. - Admin login. - Protected write routes. - Invalid
IDs. - Invalid prices. - Missing required fields.

## 17.3 Integration tests

Integration tests verify that multiple components work together.

Examples: - Create product → create seller → record price → retrieve
history. - Import CSV → query observations → verify analytics. - Admin
login → create product → public product endpoint returns it.

## 17.4 Manual acceptance checklist

  Test                       Expected result
  -------------------------- ----------------------------
  Open home page             Page loads
  Search existing product    Matching product appears
  Search unknown product     Clear empty state
  Open product               Details are displayed
  Product with history       Chart is displayed
  Product without history    No-history message appears
  Add price as admin         Observation is saved
  Add price as public user   Request is rejected
  Enter negative price       Validation error
  Import valid CSV           Valid rows are imported
  Import invalid CSV         Errors are reported
  Refresh deployed page      Data remains available
  Open on mobile             Layout remains usable

------------------------------------------------------------------------

# 18. Security and Reliability Requirements

Even a PoC should avoid basic security mistakes.

## Authentication

-   Store password hashes, never plaintext passwords.
-   Use a secure password-hashing function such as Werkzeug's password
    hashing utilities.
-   Protect admin routes on the server.
-   Do not rely on hiding admin buttons in the frontend.

## Secrets

-   Store secret keys and database credentials in environment variables.
-   Keep `.env` out of Git.
-   Use a different secret key in deployment.
-   Rotate any credential that is accidentally exposed.

## Input validation

-   Validate all fields on the server.
-   Enforce numeric and date constraints.
-   Limit CSV upload size.
-   Validate CSV headers and row count.
-   Avoid trusting filenames or client-supplied MIME types.

## Database

-   Use SQLAlchemy parameterised operations.
-   Use migrations for schema changes.
-   Back up the hosted database before risky migrations.
-   Avoid deleting historical records unless there is a clear correction
    policy.

## Web application

-   Use HTTPS in deployment.
-   Configure allowed origins if frontend and backend are hosted
    separately.
-   Disable Flask debug mode in production.
-   Return generic server errors to users.
-   Avoid exposing internal tracebacks.

## Data quality

-   Record observation time and source.
-   Display data freshness.
-   Distinguish unavailable data from zero price.
-   Never generate fake historical records to make a chart look
    populated.

------------------------------------------------------------------------

# 19. Deployment Plan

## 19.1 GitHub

GitHub stores the source code and its history. It does not, by itself,
run the application.

Repository should include: - Source code. - Tests. - Requirements
file. - README. - `.env.example`. - Sample CSV. - Screenshots. -
Architecture and setup documentation.

Repository must not include: - `.env`. - Passwords. - API keys. -
Database credentials. - Private user data. - Large generated datasets or
model files without a reason.

## 19.2 Hosting architecture

Recommended simple deployment:

``` text
User Browser
     |
     | HTTPS
     v
Hosted Flask Web Service
     |
     | DATABASE_URL
     v
Managed PostgreSQL Database
```

For a simple PoC, Flask can serve both HTML pages and API endpoints from
one service. This reduces deployment complexity.

## 19.3 Deployment checklist

1.  Push working code to GitHub.

2.  Create a hosted PostgreSQL database.

3.  Create a Python web service on a hosting provider.

4.  Connect the service to the GitHub repository.

5.  Set the build/install command.

6.  Set the start command, for example:

    `gunicorn run:app`

7.  Configure environment variables.

8.  Run database migrations.

9.  Add sample data.

10. Open the public URL.

11. Test product search and price history.

12. Verify data remains after restarting the web service.

The exact build and start commands must match the final application
entry point and hosting provider's current requirements.

## 19.4 Database persistence warning

Do not use a local SQLite file as the production database on an
ephemeral hosting filesystem. Some hosts replace local files during
redeployment or restart. Use hosted PostgreSQL for persistent deployed
data.

## 19.5 Deployment environment variables

Typical values:

``` env
SECRET_KEY=<strong-random-secret>
DATABASE_URL=<hosted-postgresql-connection-string>
FLASK_DEBUG=false
ADMIN_USERNAME=<admin-username>
ADMIN_PASSWORD_HASH=<password-hash>
```

Never paste real credentials into GitHub, screenshots, public issue
trackers, or project documentation.

------------------------------------------------------------------------

# 20. Git and GitHub Workflow

Use small commits that describe actual changes.

Suggested commit sequence:

``` text
chore: initialise Flask project
feat: add database models
feat: add product and seller APIs
feat: add price observation endpoints
feat: add price analytics
feat: add discount analysis
feat: build product search interface
feat: add historical price chart
feat: add admin data entry
feat: add CSV import
test: add API and service tests
docs: add setup and deployment guide
chore: prepare hosted deployment
```

A commit message is a short record of what changed. Do not use a commit
message that claims a feature is complete when only its UI has been
added.

Suggested branch strategy: - `main`: stable version. -
`feature/product-api`: isolated feature work. - `feature/price-history`:
price history implementation. - `feature/frontend`: interface work.

For a solo project, branches are useful but not compulsory for every
tiny change.

------------------------------------------------------------------------

# 21. README Structure

The repository README should contain:

1.  Project title.
2.  Short project description.
3.  Problem statement.
4.  Features.
5.  Technology stack.
6.  Architecture diagram.
7.  Screenshots.
8.  Local installation instructions.
9.  Environment configuration.
10. Database migration instructions.
11. Test command.
12. Deployment URL.
13. API endpoint summary.
14. Data-source and limitations note.
15. Future improvements.

Suggested test command:

``` bash
pytest
```

Suggested local run command, depending on the final entry point:

``` bash
flask --app run.py run --debug
```

------------------------------------------------------------------------

# 22. Risks and Mitigation

  -----------------------------------------------------------------------
  Risk                    Why it matters          Mitigation
  ----------------------- ----------------------- -----------------------
  Not enough historical   Analytics and ML become Start with transparent
  data                    unreliable              sample data and collect
                                                  observations

  Inconsistent product    Duplicate records       Use product IDs and
  names                   appear                  admin mapping

  Unreliable price        Misleading charts       Store source and
  sources                                         observation timestamp

  Scraping restrictions   Legal and technical     Use approved APIs or
                          risk                    manual/CSV data

  ML overfitting          Model appears accurate  Use time-based
                          only on training data   evaluation

  Hosting database resets Historical data         Use managed PostgreSQL
                          disappears              

  Feature creep           Core application never  Freeze PoC scope
                          finishes                

  Secrets committed to    Account or database     `.gitignore`,
  GitHub                  compromise              environment variables,
                                                  secret rotation

  Dependency conflicts    App works locally but   Pin tested versions
                          not when deployed       
  -----------------------------------------------------------------------

------------------------------------------------------------------------

# 23. Future Enhancements

After the hosted PoC works, possible upgrades include:

## User features

-   User registration and login.
-   Personal watchlist.
-   Target-price alerts.
-   Email notifications.
-   Product comparison.

## Data features

-   Approved marketplace API integrations.
-   Scheduled price collection.
-   Better product matching.
-   Currency and region support.
-   Data-quality indicators.

## Analytics features

-   Weekly and monthly trends.
-   Volatility analysis.
-   Seller comparison.
-   Category-level analysis.
-   CSV export.

## ML features

-   Scikit-learn forecasting.
-   TensorFlow/Keras LSTM experiment.
-   Forecast confidence intervals.
-   Model monitoring.
-   Recommendation engine.

## Engineering features

-   Docker.
-   CI workflow with GitHub Actions.
-   Structured logging.
-   Rate limiting.
-   Caching.
-   Background jobs for scheduled collection.
-   Monitoring and database backup automation.

These are future enhancements, not requirements for the first hosted
demo.

------------------------------------------------------------------------

# 24. Resume Positioning

Only use a resume description that matches the features actually
completed.

## After the core PoC

**Smart Price History & Product Analysis Platform**\
*Python, Flask, SQLAlchemy, PostgreSQL, Pandas, NumPy, JavaScript,
Chart.js*

-   Developed a Flask-based web application to manage product and seller
    price observations.
-   Designed relational database models and REST APIs for product search
    and historical price retrieval.
-   Implemented price analytics, historical trend visualisation, and
    rule-based discount analysis.
-   Built CSV import validation and deployed the application with a
    persistent PostgreSQL database.

## After the ML extension

Add a bullet only if the model is implemented and evaluated:

-   Built and evaluated a Scikit-learn price-forecasting baseline using
    time-based validation and MAE/RMSE metrics.

If a TensorFlow/Keras model is later implemented:

-   Experimented with LSTM-based time-series forecasting using
    TensorFlow/Keras and compared its performance against a naive and
    Scikit-learn baseline.

Do not list PyTorch unless you actually use it in a meaningful
experiment.

------------------------------------------------------------------------

# 25. Final Definition of Done

The PoC is ready to present when all of the following are true:

## Application

-   [ ] Flask application runs locally.
-   [ ] Home page is usable.
-   [ ] Product search works.
-   [ ] Product details load.
-   [ ] Seller information is visible.
-   [ ] Price observations can be recorded.
-   [ ] Historical price chart works.
-   [ ] Price statistics are correct.
-   [ ] Discount analysis explains its result.
-   [ ] CSV import works and reports errors.
-   [ ] Admin write operations are protected.

## Engineering

-   [ ] Database migrations are included.
-   [ ] API responses are consistent.
-   [ ] Core tests pass.
-   [ ] Invalid inputs are handled.
-   [ ] Secrets are not committed.
-   [ ] Debug mode is disabled in deployment.
-   [ ] Hosted database persists data.

## Portfolio

-   [ ] GitHub repository is public or shareable.
-   [ ] README is complete.
-   [ ] Screenshots are included.
-   [ ] Architecture is documented.
-   [ ] Setup instructions work on a clean environment.
-   [ ] Hosted demo URL works.
-   [ ] Known limitations are documented.

## ML (optional later milestone)

-   [ ] Historical data is adequate.
-   [ ] Naive baseline is implemented.
-   [ ] Scikit-learn model is evaluated.
-   [ ] Time-based split is used.
-   [ ] Metrics are documented.
-   [ ] TensorFlow/Keras is used only if justified by the experiment.

------------------------------------------------------------------------

# 26. Recommended Build Order

The safest implementation order is:

1.  Flask project setup.
2.  Database models.
3.  Product and seller APIs.
4.  Price observation APIs.
5.  Analytics functions.
6.  Discount analysis.
7.  Frontend pages.
8.  Chart integration.
9.  Admin authentication and forms.
10. CSV import.
11. Automated and manual testing.
12. GitHub documentation.
13. PostgreSQL deployment.
14. ML experiments.

**Do not begin with LSTM, TensorFlow, or PyTorch.** First build the
system that produces and stores the data those models would need.

------------------------------------------------------------------------

# 27. Project Principles

1.  **Correctness before complexity.** A correct price-history chart is
    better than an inaccurate AI prediction.
2.  **Real data before impressive claims.** Every observation should
    have a source and timestamp.
3.  **Small milestones before big rewrites.** Keep the application
    runnable throughout development.
4.  **Explainable calculations before black-box decisions.** Users
    should understand why the system labels a price in a particular way.
5.  **Test before deployment.** A public URL is not proof that the
    application works correctly.
6.  **Use tools with a reason.** Flask, Pandas, NumPy, and Scikit-learn
    have clear roles. TensorFlow/Keras and PyTorch are optional research
    extensions.
7.  **Document what is actually implemented.** The README and resume
    must reflect the working application, not the wish list.

------------------------------------------------------------------------

## Final Project Statement

The first deliverable is a hosted, usable Smart Price History & Product
Analysis Platform built with Flask, SQLAlchemy, and PostgreSQL. It will
support product search, seller information, historical price recording,
price visualisation, analytics, explainable discount analysis, and CSV
data import.

Once this foundation is reliable and enough historical data has been
collected, the project can be extended with Scikit-learn forecasting
and, if justified, TensorFlow/Keras time-series models.

**The target is not to use the maximum number of technologies. The
target is to build a complete, understandable, testable application that
demonstrates sound software engineering and a genuine use of data
analysis.**
