# Illiquid Asset Valuation & Uncertainty Calibration

## Machine Learning-Based Bond Price Prediction and Uncertainty Estimation

An intelligent machine learning application that estimates the next recorded transaction price of illiquid corporate bonds and provides mathematically grounded uncertainty estimates using group-wise conformal calibration.

The system combines historical bond transaction information, a HistGradientBoostingRegressor model and liquidity-specific uncertainty calibration to generate price predictions and prediction intervals through an interactive web dashboard.

![Architecture](architecture.png)

---

## Table of Contents

- [Project Overview](#project-overview)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Sequence Diagram](#sequence-diagram)
- [Complete Workflow](#complete-workflow)
- [Dataset and Input Features](#dataset-and-input-features)
- [Machine Learning Model](#machine-learning-model)
- [Uncertainty Calibration](#uncertainty-calibration)
- [Project Structure](#project-structure)
- [Setup and Installation](#setup--installation)
- [Usage](#usage)
- [API Reference](#api-reference)
- [Error Handling](#error-handling)
- [Testing](#testing)
- [Docker Deployment](#docker-deployment)
- [Performance Evaluation](#performance-evaluation)
- [Limitations](#limitations)
- [Future Enhancements](#future-enhancements)
- [Author](#author)

---

# Project Overview

Illiquid Asset Valuation estimates prices of non-actively traded fixed-income instruments, particularly corporate bonds.

Illiquid bonds have limited transaction information, making price estimation challenging. The system uses historical transaction features to predict the next recorded bond transaction price and provides uncertainty intervals to communicate prediction reliability.

The application:

1. Predicts the next recorded bond transaction price using historical transaction information.
2. Estimates prediction uncertainty using conformal calibration.
3. Uses separate calibration thresholds for different liquidity groups.
4. Calculates lower and upper prediction bounds.
5. Displays prediction results through an interactive React dashboard.

The system predicts the next recorded transaction price, not a guaranteed fair-market value on dates without transactions.

---

# Key Features

| Feature | Description |
|---|---|
| Bond Price Prediction | Predicts the next recorded transaction price |
| Machine Learning | Uses HistGradientBoostingRegressor |
| Liquidity Classification | Supports Illiquid, Liquid, Moderately Liquid and No Training Classification |
| Conformal Calibration | Estimates uncertainty using calibration residuals |
| Prediction Intervals | Calculates lower and upper prediction bounds |
| Interactive Dashboard | Provides a React-based user interface |
| Input Validation | Validates required and numeric input values |
| Prediction History | Maintains history using browser localStorage |
| REST API | Provides prediction functionality through FastAPI |
| Automated Testing | Tests API validation and prediction invariants |
| Docker Deployment | Packages and runs the application using Docker Compose |
| Sample Evaluation | Automatically executes a sample prediction |

---

# Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React, Vite | User interface |
| Backend | Python, FastAPI | REST API server |
| Validation | Pydantic | Request validation |
| Machine Learning | Scikit-learn | Bond price prediction |
| ML Algorithm | HistGradientBoostingRegressor | Regression model |
| Data Processing | Pandas, NumPy | Dataset processing |
| Model Storage | Joblib | Stores trained model |
| Calibration Storage | JSON | Stores calibration thresholds |
| Testing | Pytest | Automated testing |
| API Testing | FastAPI TestClient | Endpoint validation |
| Containerization | Docker | Application packaging |
| Orchestration | Docker Compose | Application execution |

---

## Sequence Diagram

The sequence diagram illustrates communication between the user, React frontend, FastAPI backend, machine learning model and conformal calibration module.

![Sequence Diagram](sequence_diagram.png)

---

# Complete Workflow

## Step 1: User Input

The user enters bond characteristics through the React dashboard and selects the appropriate liquidity classification.

The application accepts nine bond-related input features.

## Step 2: API Request

The React frontend sends an HTTP POST request to the FastAPI backend.

```http
POST /predict
Content-Type: application/json
```

## Step 3: Request Validation

FastAPI validates the submitted information using Pydantic.

- Missing required fields → **422 Unprocessable Entity**
- Invalid numeric values → **422 Unprocessable Entity**
- NaN or infinite values → **422 Unprocessable Entity**
- Invalid liquidity classification → **422 Unprocessable Entity**

## Step 4: Machine Learning Prediction

The validated input features are passed to the trained HistGradientBoostingRegressor.

The model predicts the next recorded bond transaction price.

## Step 5: Liquidity-Based Calibration

The backend identifies the selected liquidity group and retrieves its corresponding calibration threshold from the saved calibration configuration.

## Step 6: Prediction Interval Calculation

The backend calculates the lower and upper prediction bounds using the predicted price and the selected calibration threshold.

## Step 7: Response Generation

FastAPI generates a JSON response containing:

- Predicted bond price
- Lower prediction bound
- Upper prediction bound
- Uncertainty width
- Confidence level
- Liquidity group

## Step 8: Response Display

The React dashboard receives the JSON response and displays the predicted price and uncertainty interval to the user.

Prediction history is maintained using browser localStorage.

---

# Dataset and Input Features

## Dataset Information

The project uses the OSBAP daily panel TRACE corporate bond transaction dataset covering 2017–2025.

| Dataset Information | Value |
|---|---:|
| Approximate Records | 16.7 million |
| Original Columns | 32 |
| Data Domain | Corporate Bond Transactions |
| Evaluation Approach | Chronological Split |

## Dataset Splitting

The dataset is divided chronologically into training, calibration and testing portions.

| Dataset | Number of Records |
|---|---:|
| Training | 11,676,450 |
| Calibration | 2,499,885 |
| Testing | 2,498,110 |

Chronological splitting preserves time ordering and separates model training, uncertainty calibration and out-of-sample evaluation.

## Model Input Features

The model uses nine historical and bond-related features.

| Feature | Description |
|---|---|
| previous_price | Previous recorded bond price |
| previous_trade_count | Previous trade count |
| previous_qvolume | Previous quantity volume |
| previous_dvolume | Previous dollar volume |
| bond_age | Age of the bond |
| bond_maturity | Bond maturity information |
| bond_amt_outstanding | Outstanding bond amount |
| ff12num | Industry classification |
| days_since_previous_trade | Days since previous trade |

---

# Machine Learning Model

## HistGradientBoostingRegressor

The project uses HistGradientBoostingRegressor from Scikit-learn to predict the next recorded bond transaction price.

### Model Configuration

| Parameter | Value |
|---|---:|
| Maximum Iterations | 100 |
| Maximum Leaf Nodes | 31 |
| Learning Rate | 0.1 |
| Random State | 42 |

### Model Selection

- Captures nonlinear relationships between bond characteristics and transaction prices.
- Uses a tree-based gradient boosting approach.
- Applies histogram-based training.
- Supports regression using multiple numerical features.

---

# Uncertainty Calibration

## Group-Wise Conformal Prediction

A point prediction alone does not communicate how uncertain the estimated price may be.

The project uses group-wise conformal calibration to estimate prediction intervals based on absolute prediction residuals from a separate calibration dataset.

### Calibration Process

1. The trained model predicts prices for calibration observations.
2. Absolute prediction residuals are calculated.
3. Residuals are grouped according to liquidity classification.
4. A calibration threshold is determined for each group.
5. The corresponding threshold is used to calculate prediction intervals.

### Mathematical Formulation

Let:

- ŷ(x) = Predicted bond price
- qg = Calibration threshold for liquidity group g
- L(x) = Lower prediction bound
- U(x) = Upper prediction bound
- W(x) = Prediction interval width

**Lower Prediction Bound**

\[
L(x)=\hat{y}(x)-q_g
\]

**Upper Prediction Bound**

\[
U(x)=\hat{y}(x)+q_g
\]

**Uncertainty Width**

\[
W(x)=U(x)-L(x)=2q_g
\]

The nominal confidence level is 95%.

### Liquidity Groups

The application supports four liquidity classifications:

- Illiquid
- Liquid
- Moderately Liquid
- No Training Classification

Each group uses its corresponding calibration threshold. The prediction logic also supports a configured fallback threshold.

Prediction intervals are empirical uncertainty estimates under the calibration assumptions, not guarantees of future prices.

---

# Project Structure

```text
Illiquid-Asset-Valuation/
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── package.json
│   └── package-lock.json
│
├── src/
│   ├── main.py
│   ├── predict.py
│   ├── train_model.py
│   ├── prepare_data.py
│   ├── build_features.py
│   ├── split_data.py
│   └── evaluate_liquidity.py
│
├── models/
│   ├── valuation_model.joblib
│   └── calibration_thresholds.json
│
├── tests/
│   ├── test_api.py
│   └── test_invariants.py
│
├── scripts/
│   └── smoke_test.py
│
├── analysis/
├── data/
├── notebooks/
│
├── architecture.png
├── sequence_diagram.png
├── requirements.txt
├── requirements-dev.txt
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .gitignore
├── README.md
└── SUBMISSION.md
```

---

# Setup & Installation

## Prerequisites

| Requirement | Purpose |
|---|---|
| Git | Repository cloning |
| Docker Desktop | Container execution |
| Docker Compose | Application orchestration |
| Modern Web Browser | Accessing the dashboard |

## 1. Clone Repository

```bash
git clone https://github.com/Dharshinikarpagam/Illiquid-Asset-Valuation.git
cd Illiquid-Asset-Valuation
```

---

## 2. Build and Run the Application

From the project root directory, execute:

```bash
docker compose up --build
```

This single command:

1. Builds the React frontend using Vite.
2. Installs pinned Python dependencies.
3. Runs automated tests during the Docker image build.
4. Builds the production application image.
5. Starts the FastAPI backend.
6. Waits for the API health check.
7. Runs the sample bond valuation automatically.

---

## 3. Access the Application

| Service | URL |
|---|---|
| Frontend Dashboard | http://localhost:8001 |
| Backend API | http://localhost:8001/docs |

The sample evaluation runs automatically through Docker Compose.

---

## 4. Stop the Application

Press `Ctrl + C` in the terminal and execute:

```bash
docker compose down
```

---

# Usage

## Application Workflow

1. Open the dashboard at `http://localhost:8001`.
2. Enter the nine bond-related input features.
3. Select the liquidity classification.
4. Submit the prediction request.
5. View the predicted bond price.
6. View the lower and upper prediction bounds.
7. Review uncertainty width and confidence level.
8. Access previous predictions through the dashboard history.

---

# API Reference

## POST `/predict`

Generates a bond price prediction and uncertainty interval.

### Request

```json
{
  "previous_price": 100.5,
  "previous_trade_count": 5,
  "previous_qvolume": 10000,
  "previous_dvolume": 1000000,
  "bond_age": 3.5,
  "bond_maturity": 7.0,
  "bond_amt_outstanding": 500000000,
  "ff12num": 3,
  "days_since_previous_trade": 2,
  "liquidity_group": "Illiquid"
}
```

### Response

```json
{
  "predicted_price": 100.51887362206831,
  "lower_bound": 96.48785119498143,
  "upper_bound": 104.5498960491552,
  "uncertainty_width": 8.062044854173763,
  "confidence_level": 0.95,
  "liquidity_group": "Illiquid"
}
```

### Error Responses

| HTTP Code | Cause |
|---|---|
| 422 | Invalid or missing input |
| 500 | Internal server error |

Interactive API documentation:

```text
http://localhost:8001/docs
```

---

# Error Handling

| Error Type | Handling Strategy | Result |
|---|---|---|
| Missing required field | Pydantic validation | HTTP 422 |
| Invalid numeric input | Input validation | HTTP 422 |
| NaN or infinite value | Finite-value validation | HTTP 422 |
| Negative price | Positive-value validation | HTTP 422 |
| Invalid liquidity group | Request validation | HTTP 422 |
| Unknown group in prediction logic | Configured fallback threshold | Prediction uses fallback |
| Internal application error | FastAPI error handling | HTTP 500 |

---

# Testing

The project includes automated API tests and prediction invariant tests.

## Run Tests Through Docker

Build the test image:

```bash
docker build --target test -t illiquid-valuation-tests .
```

Run the tests:

```bash
docker run --rm --entrypoint python illiquid-valuation-tests -m pytest tests/ -v
```

## Test Coverage

| Test File | Purpose |
|---|---|
| `test_api.py` | Validates API requests, input constraints and boundary conditions |
| `test_invariants.py` | Checks prediction properties and invariants |

### Testing Scenarios

- Valid prediction requests.
- Missing required fields.
- Negative and zero values.
- Invalid liquidity classification.
- NaN and infinite inputs.
- Supported liquidity groups.
- Prediction interval validity.
- Repeated prediction consistency.
- Calibration fallback behavior.

### Verified Result

```text
45 passed, 1 warning
```

All 45 automated tests passed. The warning is a dependency deprecation warning.

---

# Docker Deployment

The application uses a multi-stage Dockerfile.

## Docker Build Stages

| Stage | Responsibility |
|---|---|
| Frontend Build | Builds React production assets |
| Dependencies | Installs pinned Python dependencies |
| Test | Executes automated tests |
| Production | Packages the application for execution |

Docker Compose manages two services:

- `illiquid-valuation`: Runs the FastAPI application and serves the frontend.
- `sample-evaluation`: Executes a sample prediction after the API health check succeeds.

## Deployment Verification

- Docker image built successfully.
- Backend health check passed.
- Sample prediction request returned successfully.
- Sample evaluation completed successfully.
- Frontend verified at port 8001.

The measured build and startup time using the existing Docker cache was approximately 19.66 seconds. A clean first-time build on another machine has not been independently measured.

---

# Performance Evaluation

The model was evaluated using a chronological out-of-sample test dataset.

## Overall Performance

| Metric | Result |
|---|---:|
| Mean Absolute Error (MAE) | 0.4278 |
| Root Mean Squared Error (RMSE) | 0.8125 |
| R² Score | 0.9941 |
| Prediction Interval Coverage | 95.27% |
| Average Interval Width | 3.0757 |

## Performance by Liquidity Group

| Liquidity Group | MAE | RMSE | Coverage |
|---|---:|---:|---:|
| Illiquid | 0.9935 | 1.7378 | 95.10% |
| Liquid | 0.4130 | 0.7725 | 95.60% |
| Moderately Liquid | 0.8178 | 1.2877 | 96.74% |
| Unclassified | 0.3552 | 0.7051 | 94.12% |

The results show that prediction uncertainty differs across liquidity groups. Illiquid bonds receive wider prediction intervals because their prediction errors are comparatively higher.

**Note:** The prediction target is the next recorded transaction price, not guaranteed fair-market value on a date without a transaction. Prediction intervals are empirical uncertainty estimates, not guarantees.

---

# Limitations

- The system predicts the next recorded transaction price rather than guaranteed fair-market value.
- Prediction intervals depend on calibration assumptions.
- Production-scale concurrent performance has not been benchmarked.
- A clean first-time Docker build on a separate reviewer's machine has not been independently timed.
- Larger datasets may require additional memory and processing optimization.

---

# Future Enhancements

- Incorporate additional bond characteristics and market indicators.
- Evaluate against stronger baseline models.
- Improve uncertainty calibration for extremely illiquid bonds.
- Add more stress testing and temporal validation.
- Explore additional uncertainty estimation techniques.
- Introduce batch bond price prediction.
- Extend prediction history to persistent server-side storage if required.
- Improve monitoring and logging.
- Explore scalable cloud deployment.

---

# Author

**Dharshini K**

Computer Science and Engineering  
MIT, Anna University

**College Roll Number:** 2023503521

**Project:** Yubi Engineering Campus Challenge – Problem 2

**GitHub Repository:**  
https://github.com/Dharshinikarpagam/Illiquid-Asset-Valuation

---

<div align="center">

**Illiquid Asset Valuation & Uncertainty Calibration**

Made using **React**, **FastAPI**, **Scikit-learn**, and **Docker**

</div>