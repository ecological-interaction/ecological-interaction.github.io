# Landing page authoring

The approved V0.3 About page is generated from `landing-template.md` and four independently editable annotated Mermaid sources in this directory. The renderer supports the declared annotated subset rather than a general Mermaid engine. Shared Diagram 02–04 styling is in `diagram-theme.json`; Diagram 01 retains its approved source and renderer styling.

From the repository root, regenerate in this order:

```sh
python3 -B scripts/landing/render_stories.py
python3 -B scripts/landing/render_landing.py
```

These dependency-free deterministic generators write SVG assets and interaction data to `docs/assets/landing/` and the composed Markdown to `docs/about/index.md`. Edit the template instead of the generated page. Browser CSS and JavaScript live in `docs/assets/landing/`. Diagram 01 uses two generated inline SVG fragments around a single responsive HTML description panel; its complete standalone SVG assets retain the original geometry. Diagrams 02–04 can be regenerated independently with `render_stories.py --diagram NAME`.

Analysis and Synthesis primary routes remain pending; the existing Analysis capability link points to Computation. Do not invent destinations. The regional network and atlas remain proposed research architecture.

Run the existing unittest suite and a strict MkDocs build after regeneration. Use the repository's documented source settings where needed, then preview with `.venv/bin/python -B -m mkdocs serve --dev-addr 127.0.0.1:8000`. Nothing in this authoring workflow changes publication pins or deployment configuration.
