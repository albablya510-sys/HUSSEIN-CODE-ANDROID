# HUSSEIN AI — Project Engineer Architecture (Phase 1)

## Status
- Phase: Architecture proposal
- Approval state: Awaiting user review
- Product: HUSSEIN CODE Android application
- Existing app behavior must remain intact. Preserve the visible app version label `0.9.3` unless the owner explicitly requests a version-label change.
- Existing HCL and Python editor/runtime workflows must not be replaced or routed through the wrong runtime.

## Product objective
Add one clearly visible entry button named **HUSSEIN AI** to the existing application. Tapping it opens a dedicated full-screen workspace containing the AI assistant's project-building sections. The workspace is intended to coordinate software, technical, design, video, film, animation, and game projects.

This is an extensible project-engineering platform, not a promise that every media or software deliverable can be generated locally on the phone. Specialized external model providers and build/render services may be connected as adapters when selected and configured.

## One-button experience
1. The existing home/editor screen displays one primary **HUSSEIN AI** button.
2. A tap opens a separate full-screen HUSSEIN AI workspace.
3. The workspace contains a dashboard, project brief input, project list/history, selected project workspace, phase progress, generated artifacts, and approval controls.
4. Each project resumes at its saved phase after the app is closed and reopened.

## Workspace sections
- **Project Manager:** new project, project brief, project history, status, versions.
- **AI Project Analyst:** requirements, scope, constraints, risks, acceptance criteria, and clarifying questions.
- **Software Engineering:** architecture, UI/UX, database design, source code, debugging, builds.
- **Design Studio:** brand identity, graphic design, UI mockups, image assets.
- **Video & Film Studio:** ad concepts, scripts, storyboards, shot plans, video/audio asset generation and editing workflow.
- **Animation Studio:** character sheets, scenes, storyboards, animation assets and assembly workflow.
- **Game Studio:** game concept, mechanics, levels, assets, engine/project structure, test/build workflow.
- **Files & Deliverables:** project files, previews, exports, build outputs, version history.
- **AI Conversation:** contextual discussion tied to the selected project and its current phase.

## Mandatory stage-gate workflow
Each project uses these phases:
1. Idea intake and requirements analysis.
2. Concept and experience design.
3. Technical/creative architecture and production plan.
4. Creation and implementation.
5. Testing, review, and corrections.
6. Packaging and delivery.

Phase states: `DRAFT` → `AWAITING_APPROVAL` → `APPROVED` → next phase. The system must not advance automatically. The owner can approve, request edits, or ask for a revision. Changes to an approved upstream phase mark dependent downstream artifacts as needing review; they must not silently remain approved.

## Logical architecture
- **Android UI:** one entry button and a dedicated HUSSEIN AI workspace; UI remains usable on a phone.
- **Project Orchestrator API:** validates project ownership, tracks phase state, routes tasks, and enforces approvals.
- **AI Provider Adapter:** connects to online AI services through a server-side integration; provider-specific code stays behind an adapter.
- **Specialist Tool Adapters:** separate integrations for coding/build, image/design, video/audio, animation, and game-engine workflows. Only enabled and tested adapters are presented as executable capabilities.
- **Project Workspace Service:** stores project files, generated assets, version snapshots, and delivery packages.
- **Execution & QA Workers:** run builds, tests, rendering, and validations in isolated jobs with time, memory, storage, and network limits.

## Core data concepts
- Project: owner, title, project type, brief, current phase, status, timestamps.
- Phase: project, phase number, status, submitted output, approval decision, reviewer note.
- Artifact: project, phase, type, storage reference, version, checksum, created time.
- Job: project, task type, adapter, status, logs, resource limits, output artifacts.
- Approval: project, phase, decision, owner, note, timestamp.

## Security and reliability requirements
- No API keys or provider secrets embedded in the APK.
- All project reads/writes are scoped to the authenticated owner.
- Run user-generated code and builds in isolated workers, never in a privileged backend process.
- Explicit approval before moving phases, publishing, deleting project data, or incurring paid generation/build costs.
- Show truthful capability status: available, requires connection, queued, failed, or unsupported.
- Preserve source files and existing editor/runtime features. Do not claim a build, render, or test succeeded unless its result is verified.

## Delivery milestones
A. Approve architecture and first-screen layout.
B. Inspect the Android source and add the single entry button plus the dedicated workspace shell.
C. Implement project records, phase gates, and persistence.
D. Add the AI orchestration/API connection securely.
E. Integrate specialist capabilities one domain at a time.
F. Add automated tests and produce an APK for device testing.

## Acceptance criteria for the first UI milestone
- Exactly one primary HUSSEIN AI entry button is visible on the existing home screen.
- One tap opens the dedicated HUSSEIN AI workspace.
- The workspace shows all major sections listed above, with unavailable integrations clearly marked rather than pretending to work.
- Existing editor, Python workspace, HCL execution, and web preview still work.
- The existing visible version label remains unchanged.
- Back navigation returns to the previous screen without losing the current editor content.
