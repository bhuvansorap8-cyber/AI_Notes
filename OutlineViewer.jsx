import React from "react";

export default function OutlineViewer({ outline }) {
  if (!outline || outline.length === 0) {
    return <p className="outline-empty">No outline generated yet. Upload a file and click Generate.</p>;
  }

  return (
    <div className="slides-list">
      {outline.map((slide) => (
        <div key={slide.slide} className="slide-card">
          <div className="slide-title-row">
            <h3 className="slide-title">{slide.title}</h3>
            <span className="slide-index">Slide {slide.slide}</span>
          </div>
          <ul className="slide-points">
            {slide.points.map((p, i) => (
              <li key={i}>{p}</li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
}

