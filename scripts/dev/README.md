# Isolated local preview (Windows)

From repository-root PowerShell:

```powershell
.\scripts\dev\start.ps1
```

Keep the terminal open. The launcher creates a fresh private five-merchant test environment, checks API/database and frontend health, and prints `http://127.0.0.1:3100/login` when ready. Open the printed **private synthetic account file locally** to choose a demo account; do not share it. Try Test assistant, Products & answers, Inbox and Orders.

Requires Docker Desktop, the retained pinned Node/Python dependencies and cached runtime images, an unused port3100, and8GiB forecast plus30GiB projected C: reserve. No application image build/pull or dependency installation is requested. The existing Docker build-history preflight may bootstrap/wake a BuildKit helper, including its image; that lifecycle is independent of product resources. Originals, old test data and Docera are never started or resumed. Live model, messaging, payment and carrier transports stay mocked/disabled.

The frontend uses `next dev`, avoiding a production rebuild for each new API port. Read-only assistant preview is deterministic; it does not measure Gemini quality or create orders. CLI output gives progress and private log paths without printing credentials.

Stop with Ctrl+C, or in another terminal:

```powershell
.\scripts\dev\start.ps1 -Stop -Session "<private session path printed at startup>"
```

Stop requests go only to that validated launcher session. Its owned Windows Next process tree closes, and exact owned data services receive their existing normal shutdown signals. Containers, volumes, media and evidence remain retained; there is no prune/remove operation. A failed health/setup check keeps its logs and reports the error. Interrupted provisioning finishes its current owned setup step before shutdown to avoid a race.
