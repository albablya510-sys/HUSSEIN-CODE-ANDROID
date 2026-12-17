# HUSSEIN CODE 0.15.0 — Description-Based Project Generator

## Purpose
Adds a structured project-generation workflow to the existing live HUSSEIN AI chat. The user chooses a project category and describes the desired result in Arabic or English. The app turns the brief into a detailed generation prompt and submits it to the existing authenticated HUSSEIN AI chat endpoint.

## Supported project categories
- Android application
- Web application / website
- Windows desktop application
- Game
- Image-generation application or integration code
- Video-generation application or integration code
- General software / API

## Generation contract
The AI is instructed to provide assumptions, architecture, a complete directory tree, full source/configuration files labeled with `FILE: relative/path.ext`, setup/build/run/test instructions, and acceptance tests. It must avoid placeholder implementations and keep secrets out of source code.

Image/video requests are explicitly treated as code/integration projects unless an actual image/video generation provider is connected and invoked. The assistant must disclose provider configuration, credentials, costs, and limitations rather than claiming media was generated.

## Safety and scope
- This version generates a project proposal in the AI conversation.
- It does not automatically write multiple generated files into the user's workspace.
- It does not execute generated code or publish applications.
- Existing project modification continues to require the existing explicit review/approval workflow.
- Existing HCL/Python runtime dispatch and editor behavior are preserved.

## Verification
The workflow checks the new UI, Arabic/English generation instructions, file manifest format, media integration caveat, auto-submit behavior, and version metadata before regression tests and APK build.
