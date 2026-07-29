import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { predictPrice } from "../api/predictionClient";
import { PredictionRequest } from "../types/prediction";

const FURNISHING = ["Furnished", "Semi-Furnished", "Unfurnished"];
const TRANSACTION = ["New Property", "Resale"];
const OWNERSHIP = ["Freehold", "Leasehold", "Co-operative Society", "Power Of Attorney"];
const FACING = ["East", "West", "North", "South", "North-East", "North-West", "South-East", "South-West"];

export default function PredictionForm() {
  const navigate = useNavigate();
  const [locations, setLocations] = useState<string[]>([]);
  const [form, setForm] = useState<PredictionRequest>({
    location: "",
    carpet_area_sqft: 0,
    floor_num: 0,
    bathroom: 1,
    balcony: 0,
    bedrooms: 1,
    furnishing: FURNISHING[0],
    transaction: TRANSACTION[0],
    ownership: OWNERSHIP[0],
    facing: FACING[0],
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetch("/locations.json")
      .then((res) => res.json())
      .then(setLocations)
      .catch(() => setLocations([]));
  }, []);

  const handleChange = (field: keyof PredictionRequest, value: string | number) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    if (!form.location) {
      setError("Please select a location.");
      return;
    }
    if (form.carpet_area_sqft <= 0) {
      setError("Carpet area must be greater than 0.");
      return;
    }

    setLoading(true);
    try {
      const result = await predictPrice(form);
      navigate("/result", { state: { price: result.predicted_price } });
    } catch (err) {
      setError("Something went wrong while predicting the price. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form className="card" onSubmit={handleSubmit}>
      <h2 className="card-title">Property details</h2>
      <p className="card-subtitle">Fill in what you know — every field helps sharpen the estimate.</p>

      <p className="section-label">Location & size</p>
      <div className="field-grid">
        <div className="field full">
          <label>Location</label>
          <select value={form.location} onChange={(e) => handleChange("location", e.target.value)}>
            <option value="">Select a city</option>
            {locations.map((loc) => (
              <option key={loc} value={loc}>{loc}</option>
            ))}
          </select>
        </div>

        <div className="field">
          <label>Carpet area (sqft)</label>
          <input type="number" min="0" value={form.carpet_area_sqft || ""}
            onChange={(e) => handleChange("carpet_area_sqft", parseFloat(e.target.value) || 0)} />
        </div>

        <div className="field">
          <label>Floor</label>
          <input type="number" value={form.floor_num}
            onChange={(e) => handleChange("floor_num", parseInt(e.target.value) || 0)} />
        </div>
      </div>

      <hr className="divider" />
      <p className="section-label">Rooms & amenities</p>
      <div className="field-grid">
        <div className="field">
          <label>Bedrooms</label>
          <input type="number" min="0" value={form.bedrooms}
            onChange={(e) => handleChange("bedrooms", parseInt(e.target.value) || 0)} />
        </div>
        <div className="field">
          <label>Bathrooms</label>
          <input type="number" min="0" value={form.bathroom}
            onChange={(e) => handleChange("bathroom", parseInt(e.target.value) || 0)} />
        </div>
        <div className="field">
          <label>Balconies</label>
          <input type="number" min="0" value={form.balcony}
            onChange={(e) => handleChange("balcony", parseInt(e.target.value) || 0)} />
        </div>
        <div className="field">
          <label>Furnishing</label>
          <select value={form.furnishing} onChange={(e) => handleChange("furnishing", e.target.value)}>
            {FURNISHING.map((f) => <option key={f} value={f}>{f}</option>)}
          </select>
        </div>
      </div>

      <hr className="divider" />
      <p className="section-label">Listing details</p>
      <div className="field-grid">
        <div className="field">
          <label>Transaction</label>
          <select value={form.transaction} onChange={(e) => handleChange("transaction", e.target.value)}>
            {TRANSACTION.map((t) => <option key={t} value={t}>{t}</option>)}
          </select>
        </div>
        <div className="field">
          <label>Ownership</label>
          <select value={form.ownership} onChange={(e) => handleChange("ownership", e.target.value)}>
            {OWNERSHIP.map((o) => <option key={o} value={o}>{o}</option>)}
          </select>
        </div>
        <div className="field full">
          <label>Facing</label>
          <select value={form.facing} onChange={(e) => handleChange("facing", e.target.value)}>
            {FACING.map((f) => <option key={f} value={f}>{f}</option>)}
          </select>
        </div>
      </div>

      {error && <div className="alert">{error}</div>}

      <button type="submit" className="btn" disabled={loading}>
        {loading && <span className="spinner" />}
        {loading ? "Estimating..." : "Estimate price"}
      </button>
    </form>
  );
}