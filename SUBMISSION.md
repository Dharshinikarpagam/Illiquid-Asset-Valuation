# Yubi Engineering Campus Challenge – Problem 2

Problem Title: Illiquid Asset Valuation & Uncertainty Calibration
Candidate Name:Dharshini K
Institution: MIT, Anna University
College Roll Number: 2023503521
GitHub Repository: https://github.com/Dharshinikarpagam/Illiquid-Asset-Valuation
Target Commit SHA: 7b738ece9e0dea85cf3c4456864da6ef9da8141e

## 1. Problem Definition

The objective is to develop an inference engine that estimates prices of non-actively traded fixed-income instruments and provides mathematically grounded uncertainty estimates. Illiquid bonds have limited transaction information, making price estimation challenging. The proposed system predicts bond transaction prices and provides uncertainty intervals to communicate the reliability of each prediction.

## 2. Solution Approach

The solution uses a HistGradientBoostingRegressor to predict the next recorded bond transaction price using nine historical and bond-related features.

**Workflow:**

1. User enters bond characteristics through the React dashboard.
2. FastAPI validates the submitted input.
3. The saved machine learning model predicts the bond price.
4. Group-wise conformal calibration determines the uncertainty threshold.
5. The system calculates lower and upper prediction bounds.
6. The dashboard displays the prediction and uncertainty information.

Liquidity-specific calibration thresholds are used to represent differences in prediction errors across liquidity groups.

## 3. UI Design

The React dashboard provides:

- Input fields for bond characteristics.
- Liquidity group selection.
- Predicted bond price.
- Lower and upper prediction bounds.
- Uncertainty width and confidence level.
- Prediction history using browser localStorage.

The interface communicates with the FastAPI backend through a REST API.

## 4. System Architecture & Technical Approach

The application uses React and Vite for the frontend, FastAPI for backend services, and Scikit-learn for machine learning.

**Machine Learning Model:**

HistGradientBoostingRegressor is configured with:

- Maximum iterations: 100
- Maximum leaf nodes: 31
- Learning rate: 0.1
- Random state: 42

The model uses nine features describing previous trading activity and bond characteristics. The dataset is divided chronologically into training, calibration, and testing portions.

**Conformal Prediction and Uncertainty Calibration:**

Group-wise conformal calibration uses absolute prediction residuals from a separate calibration dataset.

**Lower Prediction Bound:**

L(x) = y_hat(x) - q_g

**Upper Prediction Bound:**

U(x) = y_hat(x) + q_g

**Uncertainty Interval Width:**

W(x) = U(x) - L(x) = 2 * q_g
Where:
- y_hat(x) = Predicted bond price
- q_g = Calibrated error threshold for liquidity group g
- L(x) = Lower prediction limit
- U(x) = Upper prediction limit
- W(x) = Total prediction interval width

The nominal confidence level is 95%. Different liquidity groups have separate calibration thresholds to account for differences in prediction errors.

Joblib stores the trained model, while JSON stores calibration thresholds and model configuration.

**Deployment Architecture:**

Docker uses a multi-stage build to compile the React frontend and package the Python backend into a single deployable image. FastAPI serves the frontend and prediction API.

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

The chronological out-of-sample evaluation produced the following results:

| Metric                         | Result |
| ------------------------------ | -----: |
| Mean Absolute Error (MAE)      | 0.4278 |
| Root Mean Squared Error (RMSE) | 0.8125 |
| R² Score                       | 0.9941 |
| 95% Interval Coverage          | 95.27% |
| Average Interval Width         | 3.0757 |

**Illiquid Group Results:**

- MAE: 0.9935
- RMSE: 1.7378
- Interval coverage: 95.10%
- Average interval width: 8.0620

The results indicate that prediction uncertainty differs across liquidity groups. Illiquid bonds receive wider intervals because their prediction errors are comparatively higher.

The prediction target is the next recorded transaction price, not a guaranteed fair-market value. Prediction intervals represent empirical uncertainty estimates and are not guarantees of future prices.

## 7. Trade-Off Analysis & Scalability Limits

Group-wise conformal calibration provides liquidity-specific uncertainty estimates but may produce wider intervals for groups with fewer calibration observations.

At ten times the current data volume, data processing, memory consumption, and model inference may become bottlenecks. Potential improvements include optimized data pipelines, batch processing, caching, model optimization, and scalable deployment.

The current implementation prioritizes prediction reliability, uncertainty communication, and reproducible execution rather than large-scale concurrent processing.

## 8. AI Assistance Audit Log

**AI Tool Used:** ChatGPT

ChatGPT was used as a development assistant for technical understanding, implementation guidance, debugging, and documentation.

**Areas of Assistance:**

| Development Area | AI Assistance                                                                              |
| ---------------- | ------------------------------------------------------------------------------------------ |
| Problem Analysis | Understanding challenge requirements and illiquid asset valuation concepts.                |
| Architecture     | Guidance on React, FastAPI, and machine learning integration.                              |
| Backend          | Assistance with API structure, request validation, and prediction endpoint implementation. |
| Frontend         | Guidance on connecting React components to the prediction API.                             |
| Machine Learning | Explanations of gradient boosting, conformal calibration, and prediction intervals.        |
| Docker           | Assistance with multi-stage Docker configuration and application deployment.               |
| Debugging        | Identifying implementation issues and suggesting corrections.                              |
| Documentation    | Structuring technical documentation and submission content.                                |

**AI-Generated Flaw Identified:**

During frontend and backend integration, an AI-generated suggestion introduced a catch-all FastAPI route:

`@app.get("/{full_path:path}")`

The route was intended to serve the React application for browser requests. However, it could also return the React `index.html` file when a requested JavaScript or CSS asset did not exist. This could result in incorrect responses for missing static resources.

Additionally, the original root endpoint returned a JSON status message instead of displaying the React dashboard.

**Diagnosis and Correction:**

The issue was identified during code review by examining the FastAPI route definitions and frontend asset handling.

The implementation was corrected by:

1. Defining explicit paths for the frontend distribution directory and `index.html`.
2. Updating the root endpoint (`GET /`) to serve the React application.
3. Mounting the generated frontend assets using FastAPI `StaticFiles` at `/assets`.
4. Keeping the bond prediction endpoint (`POST /predict`) separate.
5. Removing the unnecessary catch-all route.

**Verification and Developer Responsibility:**

The corrected Dockerfile was built successfully, and the resulting container was started successfully. The trained model and calibration configuration were included in the Docker image.

These checks establish successful image construction and container startup; complete end-to-end functionality requires separate verification of frontend assets and prediction requests.

AI-generated suggestions were reviewed before implementation. The developer remains responsible for implementation decisions, testing, result interpretation, and the correctness of the final submission.

**Reflection:**

AI assistance helped accelerate development and improve understanding of unfamiliar implementation details. The identified routing flaw demonstrated that AI-generated code can contain design and integration issues. Independent review and correction were necessary to improve the reliability of the final implementation.
