# Illiquid Asset Valuation & Uncertainty Calibration

**Yubi Engineering Campus Challenge – Problem 2**

**Candidate:** Dharshini K  
**Institution:** MIT, Anna University  
**College Roll Number:** 2023503521

---

## 1. Project Overview

Illiquid Asset Valuation is a machine-learning-based application designed to estimate prices of fixed-income instruments, particularly corporate bonds that are not actively traded.

Unlike actively traded bonds, illiquid bonds have limited transaction data, making their valuation challenging.

This project develops an inference engine that:

- Predicts bond prices using historical transaction information.
- Estimates uncertainty around each predicted price.
- Generates prediction intervals using conformal calibration.
- Adjusts uncertainty intervals according to liquidity groups.
- Provides an interactive React dashboard for users.

The system returns a point estimate along with lower and upper prediction bounds.

## 2. Problem Statement

Develop an inference engine to price non-actively traded fixed-income instruments and provide point estimates accompanied by mathematically sound uncertainty metrics.

The main challenge is that illiquid bonds have fewer transactions and greater uncertainty in their observed prices.

The proposed solution uses historical bond transaction features and group-wise conformal calibration to estimate prices and quantify prediction uncertainty.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js, Vite |
| Backend | Python, FastAPI |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Model Storage | Joblib |
| Uncertainty Calibration | Conformal Prediction |
| Containerization | Docker, Docker Compose |
| API Testing | FastAPI Swagger UI |
| Automated Testing | Pytest |

## 4. System Architecture

The application follows a frontend-backend machine learning architecture.

### Frontend

- Developed using React and Vite.
- Accepts bond-related input features.
- Allows users to select a liquidity group.
- Displays predicted prices and uncertainty intervals.
- Maintains prediction history using browser localStorage.

### Backend

- Developed using FastAPI.
- Validates user input using Pydantic.
- Loads the trained machine learning model.
- Performs bond price prediction.
- Calculates lower and upper prediction bounds.
- Returns results in JSON format.

### Machine Learning Model

- Uses HistGradientBoostingRegressor.
- Uses historical transaction features.
- Applies group-wise conformal calibration.
- Produces prediction intervals based on calibration residuals.

## 5. Machine Learning Methodology

### 5.1 Input Features

The model uses the following nine features:

1. Previous Price
2. Previous Trade Count
3. Previous Quantity Volume
4. Previous Dollar Volume
5. Bond Age
6. Bond Maturity
7. Bond Amount Outstanding
8. FF12 Number
9. Days Since Previous Trade

### 5.2 Model Training

The prediction model used is:

**HistGradientBoostingRegressor**

Configuration:

- Maximum iterations: 100
- Maximum leaf nodes: 31
- Learning rate: 0.1
- Random state: 42

The dataset is split chronologically into training, calibration, and testing portions to preserve time ordering.

### 5.3 Uncertainty Calibration

Conformal prediction is used to estimate uncertainty around predicted bond prices.

The model calculates absolute residuals on the calibration dataset and obtains group-specific uncertainty thresholds.

For a predicted price:

**Lower Bound = Predicted Price − Calibration Threshold**

**Upper Bound = Predicted Price + Calibration Threshold**

**Uncertainty Width = Upper Bound − Lower Bound**

The nominal confidence level is 95%.

Different liquidity groups receive different calibration thresholds because their prediction errors may vary.

## 6. Evaluation Results

The model was evaluated using an out-of-sample test dataset.

### Overall Performance

| Metric | Result |
|---|---:|
| Mean Absolute Error (MAE) | 0.4278 |
| Root Mean Squared Error (RMSE) | 0.8125 |
| R² Score | 0.9941 |
| Prediction Interval Coverage | 95.27% |
| Average Interval Width | 3.0757 |

### Performance by Liquidity Group

| Liquidity Group | MAE | RMSE | Coverage |
|---|---:|---:|---:|
| Illiquid | 0.9935 | 1.7378 | 95.10% |
| Liquid | 0.4130 | 0.7725 | 95.60% |
| Moderately Liquid | 0.8178 | 1.2877 | 96.74% |
| Unclassified | 0.3552 | 0.7051 | 94.12% |

The results show that prediction uncertainty differs across liquidity groups.

Illiquid bonds have wider prediction intervals because their transaction information is less frequent and their observed prices are more uncertain.

**Note:** The prediction target is the next recorded transaction price. The model does not establish a guaranteed fair-market value for a bond on a date when no transaction occurs. Prediction intervals are empirical uncertainty estimates, not guarantees.

## 7. Project Structure

```text
IlliquidValuation/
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
│   └── test_invariants.py
│
├── scripts/
│   └── smoke_test.py
│
├── analysis/
├── data/
├── notebooks/
│
├── requirements.txt
├── requirements-dev.txt
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .gitignore
├── README.md
└── SUBMISSION.md
```

## 8. Installation and Execution

### Prerequisites

- Docker Desktop
- Git
- A modern web browser

### Clone the Repository

```bash
git clone https://github.com/Dharshinikarpagam/Illiquid-Asset-Valuation.git
cd IlliquidValuation
```

### One-Command Execution

From the project root directory, run:

```bash
docker compose up --build
```

This single command performs the complete application execution workflow:

1. Builds the React frontend using Vite.
2. Installs the pinned Python dependencies and builds the backend.
3. Runs automated tests during the Docker build.
4. Starts the FastAPI application.
5. Waits until the API health check succeeds.
6. Automatically executes the sample bond valuation using the `/predict` API.
7. Validates the prediction interval and reports whether the sample evaluation succeeded.

The sample evaluation runs automatically without requiring a separate command.

### Access the Application

**Frontend:** http://localhost:8001

**Backend API Documentation:** http://localhost:8001/docs

**Sample Evaluation:** Runs automatically as part of the Docker Compose workflow.

### Stop the Application

Press `Ctrl + C` in the terminal and run:

```bash
docker compose down
```

The complete application build and sample evaluation are designed to run through the single command shown above.

## 9. API Usage

The prediction endpoint is:

```text
POST /predict
```

Example request:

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

Example response:

```json
{
  "predicted_price": 100.5189,
  "lower_bound": 96.4879,
  "upper_bound": 104.5499,
  "uncertainty_width": 8.0620,
  "confidence_level": 0.95,
  "liquidity_group": "Illiquid"
}
```

The numerical response above is an example from the saved model's earlier test run.

## 10. Key Features

- Machine-learning-based bond price prediction.
- Liquidity-aware uncertainty estimation.
- Group-wise conformal calibration.
- Input validation and error handling.
- Interactive React dashboard.
- Prediction history in the browser.
- REST API using FastAPI.
- Docker-based deployment.
- Automated invariant testing using Pytest.
- Automated sample prediction using Docker Compose.
- Saved model and calibration configuration for inference without retraining.

## 11. Limitations and Future Improvements

- Incorporate additional bond characteristics and market indicators.
- Evaluate against stronger baseline models.
- Improve uncertainty calibration for extremely illiquid bonds.
- Add more stress testing and temporal validation.
- Explore additional uncertainty estimation techniques.
- Extend prediction history to persistent server-side storage if required.

## 12. Author

**Dharshini K**  
MIT, Anna University  
College Roll Number: 2023503521

**Project:** Yubi Engineering Campus Challenge – Problem 2  
**Illiquid Asset Valuation & Uncertainty Calibration**