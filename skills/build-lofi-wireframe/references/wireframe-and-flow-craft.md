# Lo-Fi Wireframe and Multi-Screen Flow Craft

Original craft reference for `/build-lofi-wireframe` and `/write-ux-brief`.
Covers Figma-first lo-fi screen composition, multi-screen flow and decision-branch
mapping, and click-through prototype wiring without relying on third-party HTML
wireframe kits.

## 1. Multi-screen flow and decision-branch mapping

Before drawing wireframes, map every PRD journey (`J-nn` / `JRN-nn`) as a
directed flow on the Figma `Customer Journey Flowcharts` page:

- **Entry trigger and actor:** Name the persona, entry point, and prerequisite
  state for each journey.
- **Explicit decision diamonds:** Draw every refusal, permission check,
  validation failure, empty state, and external handoff boundary as a labelled
  branch — never collapse error paths into happy-path prose.
- **Terminal and recovery states:** Every branch either reaches a clear
  completion state or routes back to a recoverable screen; no dangling arrows.
- **Cross-journey continuity:** Where a journey hands off to another system or
  persona (for example, an approval step or a read-only external boundary),
  mark the boundary explicitly and trace where the actor returns.

## 2. Lo-fi wireframe composition (greyscale discipline)

Keep every lo-fi wireframe structurally honest and visually neutral so reviewers
critique information architecture, terminology, and refusal clarity rather than
brand polish:

- **Strict greyscale UI:** Use neutral greys, black, and white for all UI
  surfaces, typography, borders, and controls. Only red open-issue annotation
  notes (`#D32F2F` / `#B71C1C`) are exempt.
- **Consistent spatial grid and hierarchy:** Use Auto Layout with a repeatable
  spacing scale (e.g., 4/8/16/24 px), a clear typographic hierarchy (screen
  title, section header, body, metadata), and scannable primary vs. secondary
  actions.
- **Realistic synthetic content:** Use realistic, domain-accurate synthetic
  labels, counts, timestamps, and refusal messages — never placeholder lorem
  ipsum. Never use real customer PII.
- **Six-state visibility:** Represent the required states from the brief's
  six-state matrix (default, loading, empty, error/refusal, offline, edge)
  either as dedicated frames or explicit state panels wired into the flow.
- **Red open-issue notes:** Place visible red callout notes beside affected
  controls wherever an open question (`OQ-nn` / `OPQ-nn`) or assumption
  (`ASM-nn`) affects the UI, and mirror every note on the `Gaps & Assumptions`
  page.

## 3. Unified interactive prototype wiring

Place all interactive lo-fi screens on a single unified Figma prototype page so
Present mode transitions work end-to-end without cross-page breaks:

- **100% reachability:** Every screen frame is reachable by click transitions
  from the starting screen.
- **Zero dead ends and zero broken links:** Every primary CTA, navigation link,
  modal trigger, back control, and refusal recovery path resolves to a valid
  destination frame on the same page.
- **Persona flow trace:** Walk each persona's complete end-to-end journey in
  Present mode, inspecting rendered screenshots for clipped text, overlapping
  layers, or incomplete sections before pinning the named Figma version.
