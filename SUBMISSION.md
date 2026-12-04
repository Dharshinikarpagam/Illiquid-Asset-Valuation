# Yubi Engineering Campus Challenge – Problem 2

**Problem Title:** Illiquid Asset Valuation & Uncertainty Calibration  
**Candidate Name:** Dharshini K  
**Institution:** MIT, Anna University  
**College Roll Number:** 2023503521  
**GitHub Repository:** https://github.com/Dharshinikarpagam/Illiquid-Asset-Valuation  
**Frozen Commit SHA:** To be provided separately to the campus coordinator after the final commit.

## 1. Problem Definition

The objective is to develop an inference engine that estimates prices of non-actively traded fixed-income instruments and provides mathematically grounded uncertainty estimates. Illiquid bonds have limited transaction information, making price estimation challenging. The system predicts the next recorded bond transaction price and provides uncertainty intervals to communicate prediction uncertainty.

## 2. Solution Approach

The solution uses a HistGradientBoostingRegressor to predict the next recorded bond transaction price using nine historical and bond-related features.

**Workflow:**

1. User enters bond characteristics through the React dashboard.
2. FastAPI validates the submitted input.
3. The saved machine learning model predicts the bond price.
4. Group-wise conformal calibration determines the uncertainty threshold.
5. The system calculates lower and upper prediction bounds.
6. The dashboard displays the prediction and uncertainty information.

Separate calibration thresholds are used for different liquidity groups.

## 3. UI Design

The React dashboard provides:

- Input fields for bond characteristics and liquidity classification.
- Predicted bond price.
- Lower and upper prediction bounds.
- Uncertainty width and confidence level.
- Prediction history using browser localStorage.

The frontend communicates with the FastAPI backend through a REST API. The dashboard was verified successfully at `http://localhost:8001`.

## 4. System Architecture & Technical Approach

The application uses React and Vite for the frontend, FastAPI for backend services, and Scikit-learn for machine learning.

**Machine Learning Model:**

HistGradientBoostingRegressor configuration:

- Maximum iterations: 100
- Maximum leaf nodes: 31
- Learning rate: 0.1
- Random state: 42

The model uses nine features describing previous trading activity and bond characteristics. The dataset is divided chronologically into training, calibration, and testing portions.

**Conformal Prediction and Uncertainty Calibration:**

Group-wise conformal calibration uses absolute prediction residuals from a separate calibration dataset.

- Lower bound: L(x) = ŷ(x) − qg
- Upper bound: U(x) = ŷ(x) + qg
- Interval width: W(x) = 2 × qg

Here, ŷ(x) is the predicted price and qg is the calibrated error threshold for liquidity group g. The nominal confidence level is 95%.

Joblib stores the trained model, while JSON stores calibration thresholds and model configuration.

**Deployment Architecture:**

Docker uses a multi-stage build to compile the React frontend, install pinned Python dependencies, run automated tests, and package the application. FastAPI serves the frontend and prediction API.

## 5. Invariants, Concurrency & Edge Conditions

- All required input features must be present.
- Numeric inputs must contain finite values.
- Previous price and bond amount outstanding must be positive.
- Trade counts, bond age, and maturity must be non-negative.
- Invalid inputs are rejected through Pydantic validation.
- Unknown liquidity classifications use the configured fallback threshold.
- Prediction requests do not modify the saved model.
- Prediction history is maintained separately in browser localStorage.

The current application supports individual prediction requests; production-scale concurrent performance has not been established.

## 6. Empirical Benchmarks & Performance Metrics

Chronological out-of-sample evaluation produced:

| Metric | Result |
|---|---:|
| Mean Absolute Error (MAE) | 0.4278 |
| Root Mean Squared Error (RMSE) | 0.8125 |
| R² Score | 0.9941 |
| 95% Interval Coverage | 95.27% |
| Average Interval Width | 3.0757 |

**Illiquid Group Results:**

- MAE: 0.9935
- RMSE: 1.7378
- Interval coverage: 95.10%
- Average interval width: 8.0620

Illiquid bonds receive wider intervals because their prediction errors are comparatively higher. The prediction target is the next recorded transaction price, not a guaranteed fair-market value. Prediction intervals are empirical uncertainty estimates, not guarantees.

**Testing and Deployment Verification:**

- Automated test suite: 45 tests passed.
- Docker sample evaluation: completed successfully.
- Frontend and prediction API: verified successfully.
- Measured Docker build and startup with existing build cache: 19.66 seconds.

The clean first-time build duration on a separate reviewer's machine has not been independently verified.

## 7. Trade-Off Analysis & Scalability Limits

Group-wise conformal calibration provides liquidity-specific uncertainty estimates but may produce wider intervals for groups with fewer calibration observations.

At ten times the current data volume, data processing, memory consumption, and model inference may become bottlenecks. Potential improvements include optimized data pipelines, batch processing, caching, model optimization, and scalable deployment.

The current implementation prioritizes prediction reliability, uncertainty communication, and reproducible execution rather than large-scale concurrent processing.

## 8. AI Assistance Audit Log

**AI Tool Used:** ChatGPT

ChatGPT was used for technical understanding, implementation guidance, debugging, and documentation.

**Areas of Assistance:** Problem analysis, React and FastAPI architecture, API validation, machine learning concepts, conformal calibration, Docker configuration, debugging, and documentation.

**AI-Generated Flaw Identified:**

An AI-generated suggestion introduced a catch-all FastAPI route:

`@app.get("/{full_path:path}")`

This could return React's `index.html` for missing JavaScript or CSS assets. The original root endpoint also returned JSON instead of displaying the dashboard.

**Diagnosis and Correction:**

The issue was identified during code review. The implementation was corrected by defining explicit frontend paths, serving the React application from the root endpoint, mounting generated assets through FastAPI StaticFiles at `/assets`, and keeping `/predict` separate.

**Verification and Developer Responsibility:**

The corrected Docker image built successfully. The API health check passed, the sample prediction completed successfully, and the frontend was verified in the browser. All 45 automated tests passed.

AI-generated suggestions were reviewed before implementation. The developer remains responsible for implementation decisions, testing, result interpretation, and the correctness of the final submission.

**Reflection:**

AI assistance accelerated development and improved understanding of unfamiliar implementation details. The routing flaw demonstrated that AI-generated code can contain design and integration issues. Independent review and correction were necessary to improve reliability.