# Triad of Judges — Official Seal Reference Specification

**Status:** Saved as official visual parameter baseline (`IN DEVELOPMENT` lock active on all live UI surfaces).  
**Official Master Asset:** [`assets/brand/triad-seal-official-reference.jpg`](../assets/brand/triad-seal-official-reference.jpg)  
- **Size:** `331,425` bytes  
- **SHA-256:** `197943ccc3336e94bc7e04e11c6d572a2209d9899c013bb58ba8daad41b30d7d`  
- **Source:** Designated official by Gabriel Gomes da Silva (`2026-12-26`; byte-for-byte identical to `media_1798021699655_7dc5e973.jpg` and `media_1798334700190_8e67c2c4.jpg`).

**Active Derived `IN DEVELOPMENT` Seal (Option A — Approved `2026-12-27`):** [`assets/brand/triad-seal-in-development.png`](../assets/brand/triad-seal-in-development.png)  
- **Dimensions / Size:** `512×512` transparent-alpha circular PNG · `433,562` bytes  
- **SHA-256:** `50413a8ec61bcbcde4927cdf381467bfd8fbf0531d5ae59e256699fd0132bf18`  
- **Derivation:** Preserves 100% of the official master center artwork (`MA'AT`, `PTAH`, `THOTH`, shield, ECG, silhouette, bars, orbital rings, `"TRIAD OF JUDGES • SIH/SUS • AIH ≠ PATIENT"`, `"• AIH ≠ PATIENT"`). Only the bottom-left arc (`88°–177.5°`, `r=486..558` on the `1600×1600` master) was replaced with curved **`IN DEVELOPMENT`** typography so no live surface or README displays `"VERIFIED EVIDENCE"` while external validation (`2026-12-23`) remains open.

---

## 1. Comparison of All Uploaded Copies & Deduplication Record

| Upload Artifact | Size (bytes) | SHA-256 | Relation to Official Master | Action Taken |
| :--- | ---: | :--- | :--- | :--- |
| `media_1798334700190_8e67c2c4.jpg` | `331,425` | `197943ccc3336e94bc7e04e11c6d572a2209d9899c013bb58ba8daad41b30d7d` | **Official Master (selected)** | Saved to repo as `assets/brand/triad-seal-official-reference.jpg`. |
| `media_1798021699655_7dc5e973.jpg` | `331,425` | `197943ccc3336e94bc7e04e11c6d572a2209d9899c013bb58ba8daad41b30d7d` | Byte-for-byte duplicate of Master | Not copied (outside repo, chat attachment cache). |
| `media_1797967364202_2fc2e0ad.jpg` / `media_1797941256846_47380d1d.jpg` | `209,329` | `9d2cb11f6cda5e46a035962849485fcf7da0e6036fccdb71ba93dc6a6c43890c` | Legacy lower-resolution reference (cited in earlier diary/README entries) | **Not stored in repo** (`Repo images` was empty prior to this commit); hash preserved strictly as historical provenance. |
| `media_1797939035443_df2c909f.jpg` / `media_1797939174753_b9db8990.jpg` | `207,486` | `7748f94b5ad5badc93bc38124035cd9c4aff5be945826b91b39af4785edf6a77` | Earliest draft variant (superseded) | **Not copied to repo**; lowest fidelity to current official master. |

> *Note:* Chat attachment files under `.user_uploaded/` are managed by the host client outside Git; zero obsolete seal images existed inside the repository to delete.

---

## 2. Visual Evolution Check: Official Master JPG vs. Live `triad-seal.js`

| Element | Official Master JPG (`197943cc...`) | Live `assets/js/triad-seal.js` (Evolution) | Verdict |
| :--- | :--- | :--- | :--- |
| **Outer Ring Text** | `TRIAD OF JUDGES • SIH/SUS • AIH ≠ PATIENT` / `VERIFIED EVIDENCE • AIH ≠ PATIENT` *(duplicated)* | `TRIAD OF JUDGES • SIH/SUS • AIH ≠ PATIENT` / **`IN DEVELOPMENT • PTAH • MA'AT • THOTH`** | Intentional Ma'at safeguard: prevents displaying `VERIFIED EVIDENCE` while external validation (`2026-12-23`) is open. |
| **3 Orbital Nodes** | `MA'AT` (scales, top), `PTAH` (cross, bottom-left), `THOTH` (doc/bars/pie, bottom-right) | Same 3 positions & symbols inside interlocking glowing orbits | Faithful evolution. |
| **Central Shield** | ECG waveform + child silhouette + heart + ascending bars | ECG waveform (animated pulse) + child silhouette + heart + ascending bars | Faithful evolution. |
| **Lighting & Placement** | Neo-blue radial glow on deep dark navy | Neo-blue translucent glow, **centered horizontally** (`justify-content: center`), reserved flow band (zero overlap on scroll) | Faithful evolution; `prefers-reduced-motion` freezes animations. |
| **Localization** | English-only raster text | PT UI shows **`em desenvolvimento`** label & PT `aria-label`; EN shows **`IN DEVELOPMENT`** | Compliant with WP4/WP7. |

---

## 3. Ma'at Scientific Guardrail (Why the Raw JPG Is Reference-Only Today)
The official master JPG has the words **`VERIFIED EVIDENCE`** rendered permanently into its pixels. Under the Seal Threshold Rule, **no public panel surface may display `VERIFIED EVIDENCE` while external validation is in progress**. Therefore:
- `assets/brand/triad-seal-official-reference.jpg` is stored in the repository as the **immutable visual parameter baseline** for side-by-side comparison across evolutions;
- The live UI renders `assets/js/triad-seal.js` strictly in **`IN DEVELOPMENT`** (`em desenvolvimento`) mode;
- Switching to the full `VERIFIED EVIDENCE` master artwork requires closing all P0/P1 items, completing external validation, passing Ma'at's final rubric, and explicit written authorization from Gabriel Gomes da Silva.
