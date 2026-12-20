# Legacy GitHub Pages Bridge Kit (Pending Author Authorization)

**Status:** **PREPARED LOCALLY — NOT DEPLOYED** *(requires explicit authorization from Gabriel Gomes da Silva before creating any new public repository).*

## Context
- **Former Pages URL (`HTTP 404 Site not found`):** `https://gomesai.github.io/refactored--Data-science-in-healthcare-Project-/`
- **Official Canonical URL (`HTTP 200 OK`):** `https://gomesai.github.io/sihsus-pediatric-observatory/`
- **GitHub Repository Redirect:** The repository URL itself (`https://github.com/GOMESAI/refactored--Data-science-in-healthcare-Project-`) already redirects natively to `https://github.com/GOMESAI/sihsus-pediatric-observatory`, and the GitHub profile Website link already points to the new URL.

## Options Evaluated
1. **Option A (Recommended — Zero Extra Repo):** Keep only the canonical repository `sihsus-pediatric-observatory` and update external links manually where shared. Avoids maintaining a duplicate stub repository.
2. **Option B (Optional Bridge Repo):** If external printed PDFs/CVs still circulate the old Pages URL, authorize creating a minimal public stub repository named **`refactored--Data-science-in-healthcare-Project-`** containing only `docs/legacy_pages_bridge/index.html` and enabling GitHub Pages on `main /`.
   - **Trade-off / Risk:** Breaks GitHub's native repository-level redirect from the old GitHub **code URL** to the new repo! (It fixes the old Pages `404`, but replaces the automatic repo redirect with a manual link.)
   - **Rollback:** Delete or rename the stub repository to immediately restore GitHub's native repo redirect.

## Action Gate
Do **not** create or push the stub repository until the author explicitly chooses Option B.
