from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from src.api.graph_store import GraphStore
from src.api.retrieval import answer_query


app = FastAPI(title="llm-knowledge-agent")
graph = GraphStore()


class AskRequest(BaseModel):
    query: str


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return """
<!doctype html>
<html lang="ko">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>llm-knowledge-agent</title>
    <script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
      * { box-sizing: border-box; }
      body {
        font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        margin: 0;
        padding: 0 1rem;
        line-height: 1.5;
        color: #1f2328;
      }
      header {
        border-bottom: 1px solid #d0d7de;
        padding: 1rem 0;
      }
      main {
        display: grid;
        gap: 1rem;
        grid-template-columns: minmax(220px, 280px) 1fr minmax(240px, 340px);
        margin: 1rem 0;
      }
      input, button {
        font: inherit;
      }
      input {
        border: 1px solid #d0d7de;
        margin-bottom: 0.75rem;
        padding: 0.5rem;
        width: 100%;
      }
      button {
        background: #ffffff;
        border: 1px solid #d0d7de;
        display: block;
        margin-bottom: 0.35rem;
        padding: 0.45rem 0.5rem;
        text-align: left;
        width: 100%;
        cursor: pointer;
      }
      button:hover, button.selected {
        background: #eef6ff;
        border-color: #0969da;
      }
      section {
        min-width: 0;
      }
      h1 { font-size: 1.4rem; margin: 0; }
      h2 { font-size: 1rem; margin: 0 0 0.75rem; }
      h3 { margin: 1rem 0 0.4rem; }
      a { color: #0969da; word-break: break-word; }
      .item-meta {
        color: #57606a;
        font-size: 0.85rem;
      }
      .source {
        border: 1px solid #d0d7de;
        margin-bottom: 0.75rem;
        padding: 0.75rem;
      }
      .source-title {
        font-weight: 650;
      }
      #graph {
        border: 1px solid #d0d7de;
        height: 520px;
        min-height: 420px;
        width: 100%;
      }
      .detail-panel {
        border: 1px solid #d0d7de;
        margin-bottom: 0.75rem;
        padding: 0.75rem;
      }
      .edge-list {
        max-height: 220px;
        overflow: auto;
      }
      pre {
        background: #f6f8fa;
        border: 1px solid #d0d7de;
        overflow: auto;
        padding: 1rem;
        white-space: pre-wrap;
      }
      @media (max-width: 860px) {
        main { grid-template-columns: 1fr; }
      }
    </style>
  </head>
  <body>
    <header>
      <h1>llm-knowledge-agent graph browser</h1>
    </header>
    <main>
      <section>
        <h2>Concepts</h2>
        <input id="concept-filter" placeholder="Filter concepts" aria-label="Filter concepts">
        <div id="concept-list"></div>
      </section>
      <section>
        <h2>Graph</h2>
        <div id="graph"></div>
        <h2>Selected node</h2>
        <div id="details">Select a concept or source node.</div>
        <h3>Raw response</h3>
        <pre id="raw">{}</pre>
      </section>
      <section>
        <h2>Sources</h2>
        <div id="source-list"></div>
      </section>
    </main>
    <script>
      const conceptList = document.getElementById("concept-list");
      const sourceList = document.getElementById("source-list");
      const details = document.getElementById("details");
      const raw = document.getElementById("raw");
      const filter = document.getElementById("concept-filter");
      const graphElement = document.getElementById("graph");
      let concepts = [];
      let selectedConceptId = null;
      let network = null;

      async function loadConcepts() {
        concepts = await fetch("/graph/concepts").then((response) => response.json());
        renderConcepts();
      }

      async function loadSources() {
        const sources = await fetch("/graph/sources").then((response) => response.json());
        sourceList.innerHTML = sources.map(source => `
          <div class="source">
            <div class="source-title">${escapeHtml(source.name)}</div>
            <div class="item-meta">${escapeHtml(source.source_type)}</div>
            <a href="${source.url}" target="_blank" rel="noreferrer">${escapeHtml(source.url)}</a>
          </div>
        `).join("");
      }

      function renderConcepts() {
        const keyword = filter.value.trim().toLowerCase();
        const visible = concepts.filter(concept => concept.name.toLowerCase().includes(keyword));
        conceptList.innerHTML = visible.map(concept => `
          <button class="${concept.id === selectedConceptId ? "selected" : ""}" data-id="${concept.id}">
            ${escapeHtml(concept.name)}
          </button>
        `).join("");
      }

      conceptList.addEventListener("click", async (event) => {
        const button = event.target.closest("button[data-id]");
        if (!button) return;
        selectedConceptId = button.dataset.id;
        renderConcepts();
        const data = await fetch(`/graph/concepts/${encodeURIComponent(selectedConceptId)}`).then((response) => response.json());
        renderConceptDetail(data);
        selectGraphNode(selectedConceptId);
      });

      filter.addEventListener("input", renderConcepts);

      function renderConceptDetail(data) {
        raw.textContent = JSON.stringify(data, null, 2);
        details.innerHTML = `
          <div class="detail-panel">
            <h3>${escapeHtml(data.concept.name)}</h3>
            <div class="item-meta">${escapeHtml(data.concept.id)}</div>
          </div>
          <h3>Connected sources</h3>
          ${data.connected_sources.map(source => `
            <div class="source">
              <div class="source-title">${escapeHtml(source.name)}</div>
              <div class="item-meta">${escapeHtml(source.source_type)}</div>
              <a href="${source.url}" target="_blank" rel="noreferrer">${escapeHtml(source.url)}</a>
              <p>${escapeHtml(source.summary)}</p>
            </div>
          `).join("")}
          <h3>Supporting edges</h3>
          <pre class="edge-list">${escapeHtml(JSON.stringify(data.supporting_edges, null, 2))}</pre>
        `;
      }

      function renderSourceDetail(data) {
        raw.textContent = JSON.stringify(data, null, 2);
        details.innerHTML = `
          <div class="detail-panel">
            <h3>${escapeHtml(data.source.name)}</h3>
            <div class="item-meta">${escapeHtml(data.source.source_type)} · ${escapeHtml(data.source.id)}</div>
            <a href="${data.source.url}" target="_blank" rel="noreferrer">${escapeHtml(data.source.url)}</a>
            <p>${escapeHtml(data.source.summary)}</p>
          </div>
          <h3>Connected concepts</h3>
          ${data.connected_concepts.map(concept => `
            <button data-concept-id="${concept.id}">${escapeHtml(concept.name)}</button>
          `).join("")}
          <h3>Supporting edges</h3>
          <pre class="edge-list">${escapeHtml(JSON.stringify(data.supporting_edges, null, 2))}</pre>
        `;
      }

      details.addEventListener("click", async (event) => {
        const button = event.target.closest("button[data-concept-id]");
        if (!button) return;
        selectedConceptId = button.dataset.conceptId;
        renderConcepts();
        const data = await fetch(`/graph/concepts/${encodeURIComponent(selectedConceptId)}`).then((response) => response.json());
        renderConceptDetail(data);
        selectGraphNode(selectedConceptId);
      });

      async function loadGraph() {
        const data = await fetch("/graph/visualization").then((response) => response.json());
        const nodes = new vis.DataSet(data.nodes);
        const edges = new vis.DataSet(data.edges);
        network = new vis.Network(graphElement, { nodes, edges }, {
          nodes: {
            borderWidth: 1,
            font: { size: 13 },
            shape: "dot",
            size: 14
          },
          edges: {
            arrows: { to: { enabled: true, scaleFactor: 0.45 } },
            color: "#8c959f",
            font: { align: "middle", size: 9 },
            smooth: { type: "dynamic" }
          },
          groups: {
            concept: { color: { background: "#ddf4ff", border: "#0969da" }, shape: "dot" },
            source: { color: { background: "#dafbe1", border: "#1a7f37" }, shape: "box" }
          },
          physics: {
            stabilization: true,
            barnesHut: { springLength: 130 }
          },
          interaction: { hover: true, multiselect: false }
        });
        network.on("click", async (params) => {
          if (!params.nodes.length) return;
          await showNode(params.nodes[0]);
        });
      }

      async function showNode(nodeId) {
        if (nodeId.startsWith("concept:")) {
          selectedConceptId = nodeId;
          renderConcepts();
          const data = await fetch(`/graph/concepts/${encodeURIComponent(nodeId)}`).then((response) => response.json());
          renderConceptDetail(data);
          return;
        }
        if (nodeId.startsWith("source:")) {
          selectedConceptId = null;
          renderConcepts();
          const data = await fetch(`/graph/sources/${encodeURIComponent(nodeId)}`).then((response) => response.json());
          renderSourceDetail(data);
        }
      }

      function selectGraphNode(nodeId) {
        if (network) {
          network.selectNodes([nodeId]);
          network.focus(nodeId, { scale: 1.1, animation: true });
        }
      }

      function escapeHtml(value) {
        return String(value ?? "").replace(/[&<>"']/g, (char) => ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;"
        }[char]));
      }

      loadConcepts();
      loadSources();
      loadGraph();
    </script>
  </body>
</html>
"""


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/graph/summary")
def graph_summary() -> dict[str, Any]:
    return graph.summary()


@app.get("/graph/visualization")
def graph_visualization() -> dict[str, list[dict[str, Any]]]:
    return graph.visualization()


@app.get("/graph/concepts")
def graph_concepts() -> list[dict[str, Any]]:
    return graph.concepts()


@app.get("/graph/concepts/{concept_id:path}")
def graph_concept_detail(concept_id: str) -> dict[str, Any]:
    detail = graph.concept_detail(concept_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="Concept not found")
    return detail


@app.get("/graph/sources")
def graph_sources() -> list[dict[str, Any]]:
    return graph.sources()


@app.get("/graph/sources/{source_id:path}")
def graph_source_detail(source_id: str) -> dict[str, Any]:
    detail = graph.source_detail(source_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="Source not found")
    return detail


@app.post("/ask")
def ask(request: AskRequest) -> dict[str, Any]:
    return answer_query(request.query, graph)
