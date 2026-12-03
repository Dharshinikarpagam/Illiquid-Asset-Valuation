
import { useEffect, useState } from "react";
import "./App.css";

function App() {
  const [formData, setFormData] = useState({
    previous_price: "",
    previous_trade_count: "",
    previous_qvolume: "",
    previous_dvolume: "",
    bond_age: "",
    bond_maturity: "",
    bond_amt_outstanding: "",
    ff12num: "",
    days_since_previous_trade: "",
    liquidity_group: "No Training Classification",
  });

  const [result, setResult] = useState(null);

  // Load saved prediction history
  const [history, setHistory] = useState(() => {
    try {
      return JSON.parse(
        localStorage.getItem("predictionHistory") || "[]"
      );
    } catch {
      return [];
    }
  });

  // Save history whenever it changes
  useEffect(() => {
    localStorage.setItem(
      "predictionHistory",
      JSON.stringify(history)
    );
  }, [history]);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Delete one prediction
  const deletePrediction = (id) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this prediction?"
    );

    if (confirmed) {
      setHistory((previousHistory) =>
        previousHistory.filter((item) => item.id !== id)
      );
    }
  };

  // Clear all prediction history
  const clearHistory = () => {
    const confirmed = window.confirm(
      "Are you sure you want to delete all prediction history?"
    );

    if (confirmed) {
      setHistory([]);
    }
  };

  // Handle input changes
  const handleChange = (event) => {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]:
        name === "liquidity_group"
          ? value
          : value === ""
            ? ""
            : Number(value),
    }));
  };

  // Submit bond information to FastAPI
  const handleSubmit = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        "/predict",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(formData),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Prediction failed. Please check your inputs."
        );
      }

      // Display prediction
      setResult(data);

      // Add prediction with date and time to history
      setHistory((previousHistory) => [
        {
          id: Date.now(),
          date: new Date().toLocaleString(),
          inputs: { ...formData },
          result: data,
        },
        ...previousHistory,
      ]);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // Input fields
  const fields = [
    ["previous_price", "Previous Bond Price"],
    ["previous_trade_count", "Previous Trade Count"],
    ["previous_qvolume", "Previous Quantity Volume"],
    ["previous_dvolume", "Previous Dollar Volume"],
    ["bond_age", "Bond Age (Years)"],
    ["bond_maturity", "Bond Maturity (Years)"],
    ["bond_amt_outstanding", "Amount Outstanding"],
    ["ff12num", "Industry Code (FF12)"],
    ["days_since_previous_trade", "Days Since Previous Trade"],
  ];

  return (
    <div className="app">

      {/* Header */}
      <header className="header">
        <div>
          <h1>Illiquid Asset Valuation</h1>
          <p>Bond Price Prediction & Uncertainty Calibration</p>
        </div>

        <span className="status">ML Model Active</span>
      </header>

      <main className="container">

        {/* Introduction */}
        <section className="intro">
          <h2>Bond Valuation Dashboard</h2>
          <p>
            Enter bond characteristics to estimate its price
            and prediction interval.
          </p>
        </section>

        {/* Main Dashboard */}
        <div className="dashboard">

          {/* Bond Input Form */}
          <section className="card">
            <h3>Bond Information</h3>

            <form onSubmit={handleSubmit}>
              <div className="form-grid">
                {fields.map(([name, label]) => (
                  <label key={name}>
                    {label}

                    <input
                      type="number"
                      name={name}
                      value={formData[name]}
                      onChange={handleChange}
                      step="any"
                      required
                    />
                  </label>
                ))}
              </div>

              {/* Liquidity Selection */}
              <label className="liquidity-label">
                Liquidity Classification

                <select
                  name="liquidity_group"
                  value={formData.liquidity_group}
                  onChange={handleChange}
                >
                  <option value="Illiquid">
                    Illiquid
                  </option>

                  <option value="Moderately Liquid">
                    Moderately Liquid
                  </option>

                  <option value="Liquid">
                    Liquid
                  </option>

                  <option value="No Training Classification">
                    No Training Classification
                  </option>
                </select>
              </label>

              <button type="submit" disabled={loading}>
                {loading
                  ? "Predicting..."
                  : "Predict Bond Price"}
              </button>
            </form>

            {error && (
              <p className="error">{error}</p>
            )}
          </section>

          {/* Prediction Results */}
          <section className="card results">
            <h3>Prediction Results</h3>

            {!result ? (
              <div className="empty">
                <div className="empty-icon">↗</div>

                <h4>Awaiting Prediction</h4>

                <p>
                  Enter bond information and click
                  Predict Bond Price.
                </p>
              </div>
            ) : (
              <>
                <div className="price-box">
                  <p>Estimated Bond Price</p>

                  <h2>
                    {result.predicted_price.toFixed(4)}
                  </h2>
                </div>

                <div className="metrics">
                  <div>
                    <span>Lower Bound</span>
                    <strong>
                      {result.lower_bound.toFixed(4)}
                    </strong>
                  </div>

                  <div>
                    <span>Upper Bound</span>
                    <strong>
                      {result.upper_bound.toFixed(4)}
                    </strong>
                  </div>

                  <div>
                    <span>Interval Width</span>
                    <strong>
                      {result.uncertainty_width.toFixed(4)}
                    </strong>
                  </div>

                  <div>
                    <span>Confidence Level</span>
                    <strong>
                      {(result.confidence_level * 100).toFixed(0)}%
                    </strong>
                  </div>
                </div>

                {/* Prediction Interval */}
                <div className="interval">
                  <h4>Prediction Interval</h4>

                  <div className="interval-bar">
                    <span className="interval-line"></span>
                    <span className="interval-point"></span>
                  </div>

                  <div className="interval-labels">
                    <span>
                      {result.lower_bound.toFixed(2)}
                    </span>

                    <strong>
                      {result.predicted_price.toFixed(2)}
                    </strong>

                    <span>
                      {result.upper_bound.toFixed(2)}
                    </span>
                  </div>
                </div>

                <p className="group">
                  Liquidity Group:{" "}
                  <strong>{result.liquidity_group}</strong>
                </p>
              </>
            )}
          </section>

        </div>

        {/* Prediction History */}
        <section className="card history-section">

          <div className="history-header">
            <h3>Prediction History</h3>

            {history.length > 0 && (
              <button
                type="button"
                className="clear-history-btn"
                onClick={clearHistory}
              >
                Clear All History
              </button>
            )}
          </div>

          {history.length === 0 ? (
            <div className="empty-history">
              No prediction history available yet.
            </div>
          ) : (
            <div className="history-table-wrapper">
              <table>
                <thead>
                  <tr>
                    <th>No.</th>
                    <th>Date & Time</th>
                    <th>Previous Price</th>
                    <th>Predicted Price</th>
                    <th>Lower Bound</th>
                    <th>Upper Bound</th>
                    <th>Liquidity Group</th>
                    <th>Actions</th>
                  </tr>
                </thead>

                <tbody>
                  {history.map((item, index) => (
                    <tr key={item.id}>
                      <td>{index + 1}</td>

                      <td>
                        {item.date || "Date not available"}
                      </td>

                      <td>
                        {Number(
                          item.inputs.previous_price
                        ).toFixed(4)}
                      </td>

                      <td>
                        {item.result.predicted_price.toFixed(4)}
                      </td>

                      <td>
                        {item.result.lower_bound.toFixed(4)}
                      </td>

                      <td>
                        {item.result.upper_bound.toFixed(4)}
                      </td>

                      <td>
                        {item.result.liquidity_group}
                      </td>

                      <td>
                        <button
                          type="button"
                          className="delete-btn"
                          onClick={() => deletePrediction(item.id)}
                        >
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

        </section>

      </main>
    </div>
  );
}

export default App;
