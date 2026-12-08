// Starter React component with stale-search race & clickable-div a11y bugs (SWE-FS-501)
import React, { useEffect, useState } from "react";

export function ProjectHubSearch() {
  const [query, setQuery] = useState("");
  const [items, setItems] = useState<Array<{ id: number; title: string }>>([]);

  // Bug 1: Fast typing triggers overlapping fetches without AbortController!
  useEffect(() => {
    fetch(`/api/projects?q=${encodeURIComponent(query)}`)
      .then((r) => r.json())
      .then((data) => setItems(data.items || []));
  }, [query]);

  return (
    <div style={{ padding: "16px" }}>
      <h2>Student Project Hub</h2>
      <input
        placeholder="Search projects..."
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />
      <div style={{ marginTop: "12px" }}>
        {items.map((p) => (
          // Bug 2: clickable <div> cannot be activated with Tab/Enter keyboard! Use <button>.
          <div key={p.id} onClick={() => alert(p.title)} style={{ padding: "8px", border: "1px solid #cbd5e1" }}>
            {p.title}
          </div>
        ))}
      </div>
    </div>
  );
}
