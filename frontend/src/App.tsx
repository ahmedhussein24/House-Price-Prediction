import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import HomePage from "./pages/HomePage";
import ResultPage from "./pages/ResultPage";
import NotFoundPage from "./pages/NotFoundPage";

export default function App() {
  return (
    <BrowserRouter>
      <div className="page">
        <header className="site-header">
          <Link to="/" className="wordmark">Manzil<span>.</span></Link>
          <span className="tagline">Egyptian Home Valuation</span>
        </header>
        <div className="lattice-band" />
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/result" element={<ResultPage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
        <footer className="site-footer">Manzil — estimates are informational, not a formal appraisal.</footer>
      </div>
    </BrowserRouter>
  );
}