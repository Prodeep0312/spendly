# Claude Code: Learning Sheet

## Key Concepts from Videos 1–6

**A concise guide to using Claude Code for structured, AI-assisted software development.**  
Based on CampusX’s *Agentic Coding using Claude Code* playlist.

### 1. AI Coding Beyond “Vibe Coding”

- **Vibe coding** can help explore ideas and build quick prototypes, but is less reliable for complex, maintainable software.
- **AI-assisted or agentic coding** means giving an AI coding agent a clear task, letting it inspect and work with the project, then reviewing and verifying its changes.
- Claude Code works with a project’s files and tools; strong context and human oversight are essential.
- The series previews building and deploying an expense-tracking app, including analytics and multi-agent workflows.

### 2. Setting Up Claude Code

- The setup walkthrough covers installing and authorizing Claude Code, opening a project in VS Code, preparing its environment, running the app, and connecting the work to GitHub.
- It introduces paid access and free alternatives, including Ollama-hosted or local models. Availability, pricing, and setup options can change.
- A terminal workflow lets Claude inspect the project and run development tasks; understand and review actions before approving them.

#### Quick Setup and Run Commands

Run these from the project folder. The activation command depends on your operating system:

```text
python3 -m venv venv
source venv/bin/activate          # macOS/Linux
.\venv\Scripts\Activate.ps1       # Windows PowerShell
pip install -r requirements.txt
python3 app.py                    # Windows: python app.py if needed
```

Open the app at `http://127.0.0.1:5001`. Start Claude Code from the project folder with `claude`; `claude -r` opens the previous-session picker.

For the first GitHub push, create an empty repository, then run:

```text
git init
git add .
git commit -m "Initial commit"
git remote add origin <GitHub-repository-URL>
git push -u origin main
```

#### Slash Commands Covered in Video 3

These are the built-in commands demonstrated or explained in the video. Names and behavior can vary between Claude Code versions.

| Command | Use / short example |
|---|---|
| `/exit` | End the current session. |
| `/resume` | Show past sessions and resume one. |
| `/rename <name>` | Name the current session, e.g. `/rename login-feature`. |
| `/btw <question>` | Ask a side question without adding it to the main conversation, e.g. `/btw What is a Jinja template?` |
| `/export <file.md>` | Save the conversation to a file for later reference, e.g. `/export refactor-notes.md`. |
| `/logout` and `/login` | Sign out or start the login flow to switch accounts. |
| `/model` | Open model selection and choose a model. |
| `/usage` | Check current-session and weekly usage. |
| `/extra-usage` | View options for a paid usage top-up if limits are reached. |
| `/stats` | Review usage statistics such as tokens, sessions, and activity. |
| `/insights` | Generate a detailed HTML report about usage patterns. |
| `/config` | Open settings, such as thinking mode, verbosity, or language. |
| `/permissions` | Manage whether tools are allowed, ask first, or denied. |
| `/theme` | Change the terminal interface appearance. |
| `/voice` | Toggle voice mode; hold the space bar to speak when enabled. |

#### Model Comparison from the Video

| Model | Best fit in the video |
|---|---|
| **Opus** | Most capable and costly; use for complex problems, planning, and architecture. |
| **Sonnet** | Balanced speed, quality, and cost; the everyday coding all-rounder. |
| **Haiku** | Fastest and least costly; suited to simple, repetitive tasks. |

The suggested workflow is to plan with Opus, then implement with Sonnet. Model names, pricing, and capabilities change over time.

### 3. Sessions and Slash Commands

- **Sessions** keep conversation context organized; separate sessions can help keep different tasks focused.
- **Slash commands** are shortcuts for common actions; the video focuses on built-in commands and introduces custom commands as reusable workflows.
- Custom workflows may run terminal actions, so permissions and approval prompts matter.

### 4. Making Changes with Context

- Give specific prompts: describe the requested outcome and identify relevant project files.
- Claude Code can use an image or design reference as visual context when updating a user interface.
- Work iteratively: inspect the result, give corrective feedback, and verify the final page or behavior.
- Keep changes traceable with a workflow of **session → prompt → review → commit → push**.

### 5. Context Window Management

#### What is context?

**Context** is the information Claude can use to understand a request and respond. It may include the current prompt, relevant codebase files, requirements, user stories, test cases, documentation, past AI conversation, team messages, pull-request history, GitHub issues, and tool results. Only information made available to Claude—through the conversation, project, or connected tools—can be used; it does not automatically know every project or team detail.

#### What fills the context window?

- The video describes a **rough 200K-token window** for the models discussed. Its simplified breakdown estimates about **6K tokens for system instructions**, **8K for tool definitions**, and **33K reserved for automatic compaction**. This leaves roughly **150K for active work**, rounded from the remaining capacity.
- Active context also includes project guidance such as `CLAUDE.md`, the conversation so far, Claude’s replies, tool results, and any MCP-tool or skill definitions. Both input and output tokens count.
- These figures are the presenter’s model and can vary by Claude model, version, and setup.

#### Why sessions and token use grow

- The model does not carry conversation memory between turns by itself: each request needs the earlier conversation as context, along with the new message.
- The presenter gives a **rough 6× rule of thumb**: a Claude reply may use about six times as many tokens as the user’s message. Replies, generated code, and tool output can therefore grow context quickly; this is an illustration, not a fixed ratio.
- Keep **one feature per session**. In the video’s example, putting four features into one long session uses about four times the context of separate feature sessions, because old history is repeatedly included. Treat the comparison as illustrative.
- Sub-agents have separate context windows and return a summary to the main agent. Use them for isolated or parallel exploratory tasks.

#### Checking, compacting, and resetting

| Command | Use |
|---|---|
| `/context` | Check how much of the context window is in use. |
| `/compact` | Summarize earlier conversation to free context while keeping key information. The summary is not lossless. |
| `/clear` | Clear the current conversation context. The video prefers starting a new session for a clean task boundary. |

Claude Code may **auto-compact** as the context fills, using the reserved capacity to summarize the conversation. The video recommends checking context periodically and manually compacting proactively—around **70–75% usage**—at a safe point, rather than waiting for auto-compaction during important work. Repeated compactions also use the reserved capacity.

#### Good practices

- Keep one feature or focused task per session; start a fresh session for unrelated work.
- Use clear, specific prompts instead of vague instructions.
- Monitor `/context`; compact at a safe checkpoint, not in the middle of critical work.
- Use sub-agents for independent, exploratory, or parallel tasks.
- Avoid loading large, irrelevant files into context. The video mentions ignore-file support but notes it may not always be followed perfectly.
- The presenter observes that responses can become less reliable as context gets crowded; treat the video’s token thresholds as guidance, not a guaranteed cutoff.

### 6. Project Guidance with `CLAUDE.md`

#### Why `CLAUDE.md` matters

- Language models do not remember past sessions. Without project guidance, you may need to re-explain the project, architecture, libraries, conventions, and workflows each time; omissions can lead to inconsistent changes.
- `CLAUDE.md` is a Markdown instruction file that Claude Code loads as project context. It provides durable guidance across sessions.
- Create it manually for precise, curated guidance, or run `/init` to have Claude scan the codebase and draft one. Review and edit generated guidance for accuracy.

#### What to put in it

- Project purpose and a concise description.
- Architecture, key folders/files, and where responsibilities belong.
- Coding style and conventions.
- Preferred libraries, frameworks, and technical constraints.
- Commands to install dependencies, run, test, build, and deploy the project.
- Critical rules, warnings, edge cases, and actions to avoid.

Keep project-wide guidance broadly useful; place personal or feature-specific notes at the appropriate scope.

#### `.claude/` configuration folders

The `.claude/` folder is Claude Code’s configuration “toolbox.” It can hold settings and project tools such as custom commands, rules, skills, and sub-agents.

| Location | Scope and typical use |
|---|---|
| Project `.claude/` | Applies to one repository; can contain team-shared project settings, commands, skills, and agents. Commit shared configuration when appropriate. |
| Home `~/.claude/` | Applies across projects for that user; stores personal defaults and reusable tools. It stays on that machine and is not shared with teammates. |

The video also distinguishes these three instruction-file types:

1. **Project `CLAUDE.md`** — project-wide guidance, typically kept in the repository; it can also live in the project’s `.claude/` folder.
2. **Project `CLAUDE.local.md`** — personal guidance for that project. The video says it is automatically Git-ignored, so it is not committed or shared.
3. **User-level `~/.claude/CLAUDE.md`** — personal defaults, such as preferred tools, coding style, or general working habits, applied across projects.

Use the project file for shared conventions, the local file for private project preferences, and the home-level file for preferences that apply everywhere.

## Main Takeaway

Use Claude Code as a capable assistant—not an unchecked autopilot: provide relevant context, make requests precise, review its work, and verify changes before sharing them.

### Source Videos

1. [Learn AI Coding the Right Way (No Vibe Coding)](https://youtu.be/K_KIQA849cs)
2. [How to Setup Claude Code on your System](https://youtu.be/YjLF6jTyAVk)
3. [Slash Commands in Claude Code](https://youtu.be/eW9FADWxS1k)
4. [Making Code Changes using Claude Code](https://youtu.be/-Lt-ntUDj-g)
5. [Context Window Management in Claude Code](https://youtu.be/lN5tLx2_7HQ)
6. [Claude.md | Claude Code — The Most Important File](https://youtu.be/QzA12C5NsjU)
