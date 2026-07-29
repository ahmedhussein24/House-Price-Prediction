import { useLocation, Link } from "react-router-dom";
import { useEffect, useState } from "react";

export default function ResultPage() {
  const location = useLocation();
  const price = location.state?.price as number | undefined;
  const [displayValue, setDisplayValue] = useState(0);

  useEffect(() => {
    if (price === undefined) return;
    const duration = 900;
    const start = performance.now();

    const step = (now: number) => {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      setDisplayValue(Math.round(price * eased));
      if (progress < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }, [price]);

  if (price === undefined) {
    return (
      <div className="notfound-wrap">
        <p>No prediction available.</p>
        <Link to="/" className="result-link">Go back</Link>
      </div>
    );
  }

  return (
    <div className="result-wrap">
      <div className="result-card">
        <p className="result-eyebrow">Estimated value</p>
        <p className="result-price">
          <span className="result-currency">EGP</span>
          {displayValue.toLocaleString()}
        </p>
        <p className="result-note">Based on comparable listings and the details you provided.</p>
        <Link to="/" className="result-link">Estimate another property</Link>
      </div>
    </div>
  );
}