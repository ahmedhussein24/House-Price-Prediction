import PredictionForm from "../components/PredictionForm";

export default function HomePage() {
  return (
    <>
      <section className="hero">
        <div className="lattice-bg" />
        <div className="hero-content">
          <p className="hero-eyebrow">Instant estimate</p>
          <h1 className="hero-title">
            <span className="line">What's your home</span>
            <span className="line">worth in Egypt?</span>
          </h1>
          <p className="hero-sub">
            Enter your property's details below and get an estimated market price in Egyptian Pounds, powered by a model trained on real listing data.
          </p>
        </div>
      </section>
      <div className="form-wrap">
        <PredictionForm />
      </div>
    </>
  );
}