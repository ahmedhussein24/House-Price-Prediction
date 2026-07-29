import { Link } from "react-router-dom";

export default function NotFoundPage() {
  return (
    <div className="notfound-wrap">
      <h1 className="notfound-code">404</h1>
      <p>This page doesn't exist.</p>
      <Link to="/" className="result-link">Back to home</Link>
    </div>
  );
}