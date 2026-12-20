# Claude Code: Learning Sheet

## Key Concepts and Workflows

**A concise guide to using Claude Code for structured, AI-assisted software development.**  
Use these notes as a practical reference; product controls and capabilities can change by version.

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

#### Useful built-in slash commands

Common built-in commands include the following. Names and behavior can vary between Claude Code versions.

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

#### Choosing a model

| Model | Typical fit |
|---|---|
| **Opus** | Most capable and costly; use for complex problems, planning, and architecture. |
| **Sonnet** | Balanced speed, quality, and cost; the everyday coding all-rounder. |
| **Haiku** | Fastest and least costly; suited to simple, repetitive tasks. |

One possible workflow is to plan with a more capable model, then implement with a faster, lower-cost model when appropriate. Model names, pricing, and capabilities change over time.

### 3. Sessions and Slash Commands

- **Sessions** keep conversation context organized; separate sessions can help keep different tasks focused.
- **Slash commands** are shortcuts for common actions; custom commands can turn repeatable prompts into reusable workflows.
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

- Context-window capacity varies by model and setup. One illustrative estimate for a 200K-token window allocates about **6K tokens for system instructions**, **8K for tool definitions**, and **33K for automatic compaction**, leaving roughly **150K for active work**.
- Active context also includes project guidance such as `CLAUDE.md`, the conversation so far, Claude’s replies, tool results, and any MCP-tool or skill definitions. Both input and output tokens count.
- These figures are illustrative and can vary by Claude model, version, and setup.

#### Why sessions and token use grow

- The model does not carry conversation memory between turns by itself: each request needs the earlier conversation as context, along with the new message.
- A **rough 6× rule of thumb** estimates that a Claude reply may use about six times as many tokens as the user’s message. Replies, generated code, and tool output can therefore grow context quickly; this is an illustration, not a fixed ratio.
- Keep **one feature per session**. Combining several features in one long session can use substantially more context than separate sessions because prior history is repeatedly included.
- Sub-agents have separate context windows and return a summary to the main agent. Use them for isolated or parallel exploratory tasks.

#### Checking, compacting, and resetting

| Command | Use |
|---|---|
| `/context` | Check how much of the context window is in use. |
| `/compact` | Summarize earlier conversation to free context while keeping key information. The summary is not lossless. |
| `/clear` | Clear the current conversation context. Starting a new session is another way to establish a clean task boundary. |

Claude Code may **auto-compact** as the context fills, summarizing the conversation. Check context periodically and consider compacting proactively—around **70–75% usage**—at a safe point rather than waiting for auto-compaction during important work. Treat this threshold as a rough guideline; repeated compactions also use capacity.

#### Good practices

- Keep one feature or focused task per session; start a fresh session for unrelated work.
- Use clear, specific prompts instead of vague instructions.
- Monitor `/context`; compact at a safe checkpoint, not in the middle of critical work.
- Use sub-agents for independent, exploratory, or parallel tasks.
- Avoid loading large, irrelevant files into context. Ignore-file support can help, but should not be treated as a perfect boundary.
- Responses can become less reliable as context gets crowded; treat token thresholds as guidance, not a guaranteed cutoff.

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

Instruction-file scopes include:

1. **Project `CLAUDE.md`** — shared project guidance, usually in the repository root. Project-level guidance can also be organized in the `.claude/` folder.
2. **Project `CLAUDE.local.md`** — private, project-specific guidance. Check your ignore configuration to ensure it is not committed or shared.
3. **User-level `~/.claude/CLAUDE.md`** — personal defaults, such as preferred tools, coding style, or general working habits, applied across projects.

Use the project file for shared conventions, the local file for private project preferences, and the home-level file for preferences that apply everywhere.

#### Folder-specific guidance for large projects

- A subfolder can have its own `CLAUDE.md` for area-specific context, such as frontend, backend, or database conventions. This can keep guidance relevant to the files Claude is working with.
- Keep the root file concise and split topic-specific guidance into `.claude/rules/` files (for example, coding style, testing, security, or API conventions). Rules can be scoped to relevant files and work.
- You can also organize details in separate files and reference/import them from the main guidance instead of keeping everything in one long file.
- These approaches reduce repeated or irrelevant context and make the guidance easier to maintain.

#### Keeping guidance effective

- Start with `/init`, then remove generated details that are unnecessary or not useful. Commit shared project guidance and configuration with the project.
- Keep `CLAUDE.md` focused on rules that apply broadly to the project. Mark an instruction as **important** only when it is truly critical.
- Keep the file under about **200 lines** as a rule of thumb, not a hard product limit. For each line, ask whether removing it could cause Claude to make a mistake. If not, consider removing it.
- Treat the file as a living document: update it as features are added, remove outdated guidance, and periodically review it for drift.
- If Claude repeatedly makes the same mistake, correct it and codify the rule in the appropriate guidance file rather than repeating the correction in every session.

#### Auto memory and `/memory`

- **Auto memory** lets Claude save useful project learnings, patterns, and preferences as work progresses, then reuse them in later sessions—for example, remembering a project’s preferred currency.
- Project memory is commonly stored under `~/.claude/projects/<project>/memory/`, with a `MEMORY.md` file. Only a limited portion may be loaded in a new session, so manage the file if it grows.
- `/memory` opens memory options for viewing or editing project and user guidance, or opening the auto-memory folder. Claude may also save useful decisions from a completed session automatically; review memory to keep it accurate.
- `CLAUDE.md` and auto memory both provide persistent context, but people curate `CLAUDE.md` while Claude primarily maintains auto memory. Review both so stale or incorrect notes do not carry forward.

### 7. Spec-Driven Development (SDD)

#### Vibe coding vs. SDD

- **Vibe coding**: describe an idea conversationally, let an AI coding tool build it, then iterate with feedback. It is quick and approachable, but can leave important decisions to the AI and produce results that differ from expectations.
- **Spec-driven development (SDD)**: write and review a detailed specification before coding. It captures the key decisions and serves as the shared source of truth for what the feature should do, keeping the developer in control and guiding the AI toward a more predictable result.

#### What belongs in a spec sheet?

An ideal feature spec briefly covers:

1. **Problem statement** — why the feature is needed.
2. **Functional requirements** — what it must do.
3. **Input and expected output** — user actions and resulting behavior.
4. **Constraints** — performance, device/layout, and other limits.
5. **Edge cases and handling** — empty, failed, or unusual scenarios.
6. **Acceptance criteria** — observable conditions that define completion.

#### Example spec: Chat History Sidebar

| Section | What it says |
|---|---|
| **Problem** | Users create multiple chats but have no easy way to revisit or continue past conversations. |
| **Feature** | Add a sidebar listing past chats with short, readable titles generated from each chat’s first message. |
| **Interaction / behavior** | Selecting a chat loads that conversation in the main chat area. |
| **Constraints** | Sidebar loads within about one second, works on standard laptop screens, keeps titles concise, and handles a reasonable number of chats smoothly. |
| **Edge cases** | Show an empty-state message when there are no chats; show an error if a chat cannot load; truncate long first messages when generating titles. |
| **Acceptance criteria** | Users can see past chats, identify them by title, select one to reopen it, and receive appropriate empty/error states. |

#### SDD workflow

1. **Write and review the spec.** Keep it focused on the product need and expected behavior.
2. **Create and review a technical design plan.** Translate the approved spec into an implementation approach: objective, technology stack, high-level frontend/backend/database architecture, data model, key technical decisions, functional flows, and relevant APIs. Choose technologies to fit the project.
3. **Break the plan into tasks.** For the sidebar example, work through data/models, backend endpoints, frontend UI, then integration. Tasks can be assigned or tracked separately.
4. **Implement and validate.** Build from the reviewed plan, then check the result against the spec’s acceptance criteria. Tests can help verify requirements.

Keep the product spec separate from the technical design: the spec explains **why and what**, while the design explains **how**. This lets one technology-independent spec support different implementation plans if the tech stack changes.

#### Using SDD with Claude Code

- Claude can draft a spec from a feature request, but the developer should review and approve it.
- Claude can help turn the spec into a technical plan using Plan Mode, create implementation tasks, and assist with coding and tests. Review the plan and generated work at each stage.
- The process is iterative with human checkpoints: **spec → review → technical plan → review → tasks → code → validate against spec**.

#### SDD vs. vibe coding: trade-offs and fit

| Aspect | Vibe coding | Spec-driven development |
|---|---|---|
| Starting point and decisions | Rough idea or prompt; the AI fills gaps. | Written requirements; the developer defines decisions and expected behavior. |
| Control and speed | Faster to start, with less developer control. | More planning up front; greater control and traceability. |
| Results and debugging | Can be unpredictable; large generated changes may be hard to understand. Debug by describing problems and iterating. | Aims for more consistent results; compare behavior with the spec to find gaps. It can still fail through over-engineering, so review scope and implementation. |
| Best fit | Prototypes, exploration, and small side projects. | Serious or production-oriented systems where requirements, maintainability, and predictable behavior matter. |
| Skills | Useful even when the user has limited coding knowledge. | Requires enough programming and technology knowledge to write and review the spec and guide the AI. |

#### Feature branch and GitHub workflow

Start from the latest code and create a dedicated feature branch. Do the full SDD cycle on that branch. After implementation and validation, commit and push the changes, open a pull request (PR), merge it after review, then remove the feature branch and return to the updated main branch. This keeps feature work isolated and makes the review, merge, and cleanup steps explicit.

### 8. Plan Mode, Extended Thinking, and Ultraplan

#### From a spec to an implementation plan

- The **spec** records the required behavior and constraints; the **implementation plan** translates those requirements into a technical sequence of changes based on the actual codebase.
- A spec may describe the database schema, table columns and constraints, required database functions, files to update, implementation rules, and acceptance criteria. The plan works out how to make those changes in the existing project.
- Enter Plan Mode using the current interface or command available in your Claude Code version. Ask Claude to read the spec and relevant existing files, explore the codebase, and produce a detailed plan. You can ask it to save the plan to a project location such as `.claude/plans/`.
- Plan Mode is intended for exploration and planning before coding: Claude reads the relevant project context and proposes changes without editing project files. Review the plan for missing requirements, unnecessary scope, file choices, and consistency with the project before approving implementation.
- After approval, let Claude execute the plan, inspect the changes, run tests, and check each acceptance criterion against the spec. Iterate if anything is missing; a generated plan or a successful test run is not a substitute for human review.

#### Extended thinking and effort level

- **Extended thinking** gives Claude additional reasoning time before it responds. Think of it as a scratchpad or whiteboard: reason through a complex task first, then present the result. It can help with planning and difficult problems, while using additional tokens.
- **Effort level** controls how much reasoning effort Claude can spend. Available options may include **low, medium, high, max**, or **auto**, depending on the model and version. Higher effort can help with complicated, multi-file, or architectural work, but can cost more and take longer. Use medium-to-high for substantial planning and reserve the maximum for unusually difficult work.
- Treat the exact controls and available levels as version- and model-dependent; check the current Claude Code interface and model support.
- Choosing a capable model also matters: use a stronger model for complex codebase exploration and planning, then a faster or lower-cost model for implementation when appropriate. Balance expected quality against latency and usage cost.

#### Ultraplan

- **Ultraplan** is a remote/cloud planning workflow for especially complex features. Rather than building the plan only in the local terminal session, Claude Code for the web prepares it in a cloud environment, where you can review and edit it. Availability and the command or entry point may vary by version.
- When satisfied, approve the plan and either send it back to the terminal for local implementation or continue with the available web workflow. Keep the same human review and spec-validation checkpoints as regular Plan Mode.
- Use it when a feature needs unusually deep exploration or planning; for straightforward changes, regular Plan Mode is generally simpler. Availability, model details, and exact options may change over time.

#### Feature branch: implement, merge, and clean up

1. Update your local main branch from the remote, then create a feature branch from it (for example, `feature/database-setup`).
2. On the feature branch, write/review the spec, generate and review the plan, implement, and validate against the spec and tests.
3. Stage the intended changes, commit with a meaningful message, and push the feature branch to the remote.
4. Open a PR with **main as the base** and the feature branch as the compare/head branch. Review the diff and checks, resolve any conflicts, then merge the PR.
5. After merging, delete the **remote** feature branch in the PR interface if offered. Switch your local checkout to main and pull the latest remote main so it contains the merged work.
6. Only then delete the **local** feature branch. This leaves your local main current and avoids losing unmerged work.

The short sequence is: **feature branch → spec → reviewed plan → implementation → validation → commit/push → PR → merge → update local main → delete feature branch**.

### 9. Custom Slash Commands and a Repeatable Feature Workflow

#### Why and where to use custom slash commands

- A custom slash command is a saved, reusable prompt for a workflow you repeat. It helps avoid retyping instructions and makes a process more consistent; it does not replace reviewing the result.
- Store custom commands as Markdown instructions in the supported commands folder. Project-scoped commands are available in that project and can be shared with the team; user-scoped commands are personal and reusable across projects.
- Give each command a clear purpose, useful description, expected inputs, detailed steps, and only the tool access it needs. Test it on a safe development database and review any proposed writes. Folder conventions, permissions, and refresh behavior can vary by Claude Code version.

#### Seeding development data

- **`/seed-user`** creates one realistic demo user in the users table. The command should first understand the project’s database schema and helper functions, avoid duplicate email addresses, use the project’s password-hashing behavior, and report the created user without exposing sensitive data.
- The expense-seeding command adds realistic sample expenses for a specified user. The example accepts the user identifier, how many expenses to add, and a lookback period in months, then spreads dates across that period.
- Validate the requested inputs and confirm that the user exists before inserting expenses. After running either seeding workflow, inspect the database or app to verify the result. Use these commands for development/demo data, not production records.

#### Generating a spec with `/create-spec`

- A **`/create-spec`** command can take a feature number and name, then research the project before drafting a spec. It can read project guidance, relevant application and database files, and existing specs so the new feature fits the architecture and numbering.
- It checks whether the feature is already covered or complete, derives a consistent title/slug, and asks for clarification rather than guessing when key input is missing. The generated spec is saved in the project’s specs folder.
- Treat the generated document as a draft: review its scope, user behavior, constraints, edge cases, and acceptance criteria, and correct it before implementation.

#### From generated spec to merged feature

1. Keep the reusable command definitions available on the current main branch. Create a dedicated feature branch from the latest main before starting feature work.
2. Run **`/create-spec`** on that feature branch with the next feature number and feature name. Review the generated spec and make any needed corrections.
3. Switch Claude Code to Plan Mode. Ask it to read the generated spec and relevant project files, produce a detailed implementation plan, and not write code while planning. Review the plan before approving implementation.
4. Implement the approved plan, inspect the changes, run the app/tests, and verify the feature against the spec’s acceptance criteria. Fix gaps before committing.
5. Commit and push the feature branch, then open a PR with main as its base. Review the changes and checks, resolve any conflicts, and merge the PR.
6. Delete the merged remote feature branch if offered. Switch the local checkout to main and pull the latest remote main so it contains the merge; then delete the local feature branch.

The sequence is: **reusable commands → feature branch → generated/reviewed spec → reviewed plan → implementation and validation → PR and merge → update main → remove feature branch**.

### 10. Claude Code Skills

#### Why skills are useful

- Claude and other general-purpose models can reason and create across many areas, but they do not automatically know a particular company’s standards, preferred process, or domain-specific details.
- Repeating a long prompt for every task is error-prone and can consume context even when the instructions are irrelevant. A skill packages reusable specialist guidance, related resources, and optional tools in a format that can be shared and improved.
- Skills are most useful for specialized workflows that recur. They can also be combined into a larger workflow, such as reading a PDF, extracting its tables, then creating a presentation.

#### General ability vs. a company-specific PPT skill

- A general model may know how to structure slides and use charts, but it will not necessarily know a company’s brand, approved fonts and colors, management’s preferred style, or when to use a chart, table, or visual.
- A company’s presentation skill can capture those rules, reusable templates, and design references. When a presentation task matches the skill’s description, Claude can apply that specialized guidance rather than guessing from generic presentation conventions.
- The same idea applies to other work, such as following a company’s UI design system or a team’s data-analysis standards.

#### What a skill is and how it is organized

- A skill is a folder containing a required **SKILL.md** file and, when needed, supporting resources. Common scopes include project skills under the project’s **.claude/skills/** folder, which can be shared with the team, and personal skills under **~/.claude/skills/**, which are available across that user’s projects.
- Each skill has its own folder. It contains **SKILL.md** and may also contain organized reference documents, scripts, templates, or other assets. Keep supporting material near the skill that uses it.
- The top of **SKILL.md** has YAML front matter with a skill name and a clear description. The name identifies the skill; the description tells Claude what the skill does and when it is relevant, helping it select the right skill.
- The Markdown body contains the actual workflow: task-specific instructions, standards, decision rules, expected inputs and outputs, pitfalls, and validation steps. It can link to supporting files using relative references instead of putting every detail into the main file.
- Keep the main instructions focused and make resource links clear. A reference, script, or template is useful only if the skill explains when and how to use it.

#### Progressive disclosure: load information when it is needed

1. **Skill discovery:** concise metadata—especially the name and description—lets Claude know what skills are available without loading every detailed instruction.
2. **Skill activation:** when the user’s request matches a skill, Claude loads that skill’s SKILL.md instructions.
3. **Supporting resources:** the skill can direct Claude to load a particular reference, template, or script only when the task needs it.

This staged loading keeps large instructions and resources out of the active context until they are relevant, while still making specialized guidance available on demand.

### 11. Claude Code Subagents

#### Why use subagents?

- LLMs are stateless: the conversation history and relevant project context must be provided again as work continues. On a large codebase, repeatedly carrying broad context can use tokens quickly, increase cost, and crowd the context window.
- A subagent handles a focused task in its own context, then returns its findings or result to the main agent. This can keep the main conversation focused and is especially useful for research or analysis that would otherwise add lots of detail.
- Subagents can specialize work and run independent tasks in parallel. They add value when the tasks are separable; parallel agents editing the same files can conflict, so divide work along clear boundaries.

#### What they are and how they work

- A subagent is a delegated assistant with its own task, context, and configured capabilities. The main agent assigns work, receives a concise result, and continues with that information.
- Delegation can be **implicit** (Claude chooses an agent based on the request) or **explicit** (you ask Claude to use a particular agent).
- Subagents are not a guarantee of lower cost: they create additional work/calls. Use them when context isolation, specialization, or parallel execution is worth it.

#### Types and examples

- **Built-in subagents:** **Explore** can help understand a codebase, **Plan** can develop an implementation plan, and a **general-purpose** agent can handle read/write tasks.
- **Custom subagents:** tailored to a project or recurring role, such as codebase researcher, implementer, code reviewer, test runner, security reviewer, or web researcher.
- **Scope:** user-level agents are reusable across that user's projects; project-level agents are intended for the current project.
- **Real-world workflows:** delegate codebase exploration before planning; use separate agents for review and testing; or split independent feature work among agents. Parallel edits to the same file are a poor fit because they can conflict.

#### What can be configured for a custom subagent?

- **Tools:** grant only what the role needs—for example, read/search tools for exploration, write tools for implementation, or web search for research.
- **Instructions/system prompt:** define the agent's role, task boundaries, and expected approach.
- **Model:** choose a model suited to that agent's work.
- **Permissions and hooks:** control what it may do and which hooks apply.
- **Skills:** decide which specialized skills it can use.
- **How it is selected:** Claude may choose a suitable agent from its description, or you can request one explicitly.

Exact configuration fields and file locations can vary by Claude Code version; consult the current custom subagent documentation when creating one.

### 12. Claude Code and MCP

#### What MCP is and why it helps

- **MCP (Model Context Protocol)** is an open standard for connecting AI clients such as Claude Code to external tools, services, and data sources through a consistent interface.
- Before a standard protocol, each app or service needed its own custom integration. MCP reduces that one-off work: connect a compatible server, then Claude can use the tools it exposes from the conversation.
- MCP extends Claude Code beyond its built-in capabilities—for example, querying a database, reading a Figma design, or working with GitHub repositories, issues, and pull requests.

#### Adding and checking servers

- Run the server's setup instructions from a terminal. `claude mcp add` is the CLI entry point; the exact options depend on whether the server is a remote URL or a local process. Use the current server documentation for its endpoint, launch command, and authentication steps.
- Common forms are `claude mcp add --transport http <name> <server-url>` for a remote server and `claude mcp add --transport stdio <name> -- <launch-command> [args]` for a local server. The database example needs the correct local SQLite file path; GitHub and Figma setup must follow their current authentication and server instructions rather than assuming one universal command.
- Choose the appropriate scope: local for your current setup, project when the team should share the configuration, or user when you want it available across your projects. Avoid adding credentials to shared project configuration.
- In Claude Code, use **`/mcp`** to see configured servers and their connection status, and to inspect available actions. After adding or changing a server, restart/reopen Claude Code if it does not appear; use the status or error details to troubleshoot.
- Approve tool calls carefully. Give each server only the access it needs; keep tokens private, use narrow permissions, and revoke or rotate credentials if they are exposed.

#### Common integrations

- **SQLite/database:** Add a compatible database MCP server and point it to the database file. Once connected, Claude can list tables, explain schemas, and answer questions such as total spending by category in natural language. Check database paths and permissions, and take care with write-capable tools.
- **Figma:** Authenticate the Figma integration, provide a design link, and ask Claude to implement the design. MCP can bridge designer handoff and implementation; still compare the UI with the source design.
- **GitHub:** Connect and authenticate the GitHub server, then verify it in **`/mcp`**. Claude can help with repositories, issues, and pull requests, and may be able to take actions. Use a narrowly scoped token and review write actions—such as closing or merging a PR—before approving them.

#### Other useful MCP server categories

- **Docker:** inspect or manage containers and related development environments.
- **Jira:** read or update issues and project work.
- **Slack:** search messages or work with channels, subject to workspace permissions.
- **Azure:** interact with selected cloud resources and services.

Availability, transport, permissions, and setup vary by server; prefer trusted, maintained server documentation and grant only the access required.

### 13. Hooks in Claude Code

#### LLM, harness, and why hooks matter

- An **LLM (large language model)** interprets a request and proposes the next response or action. Its output is probabilistic: the same prompt can lead to different choices, and it can misunderstand, hallucinate, or recommend an unsafe operation.
- A **coding harness** is the surrounding software that gives the model tools and context, executes tool calls, manages permissions and session state, and returns results. Claude Code is a harness built around an LLM; the model alone does not read or edit project files. The harness channels the model's capabilities into useful work.
- Three analogies help explain the relationship: **horse-and-carriage** (raw power guided by structure), **brain-and-body** (the LLM reasons and proposes actions while the harness carries them out), and **boss-and-employee** (the harness may execute an incorrect instruction unless safeguards intervene). Hooks add predictable checks and actions at defined points.
- Written project instructions (such as `CLAUDE.md`) guide the model, but are not a deterministic enforcement mechanism. Hooks let developers run predefined logic in response to lifecycle events, making selected rules enforceable regardless of the model's intentions.

#### Prompt-to-action flow and the agent loop

1. The user submits a prompt to Claude Code, the harness.
2. The harness sends the prompt and relevant context to the LLM hosted on Anthropic's servers.
3. The LLM reasons and may return a structured tool call (for example, read a file, edit code, or run a command).
4. The harness processes the tool call, applies permission checks and any matching hooks, executes allowed tools, and sends their results back to the LLM.
5. The model may request more tools, so this repeats until it returns a final response. This repeated model → tool → result cycle is the **agent loop**.

#### Session lifecycle and hook events

- A **session lifecycle** is the span from starting Claude Code to ending the session. It can contain multiple user prompts, each with its own agent loop.
- A simplified flow is **session starts → user submits prompt → agent loop runs → task finishes → user submits another prompt or ends the session**.
- Hooks attach to named lifecycle events. Common examples include `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `Stop`, subagent start/stop, and `SessionEnd`. `PreToolUse` occurs before a tool runs; `PostToolUse` occurs after a successful call. The full event list depends on the Claude Code version and is documented in the Hooks reference.

#### What a hook is and common uses

- A **hook** is programmer-defined automation—commonly a shell command or script—that Claude Code runs automatically when a configured event occurs and its conditions match. Depending on the hook type and event, it can inspect event data, perform an action, or influence whether an operation proceeds.
- **Formatting:** run a formatter after code edits so style remains consistent across files and sessions.
- **Linting and quality checks:** detect suspicious patterns, unused imports, undefined variables, or unreachable code.
- **Safety:** block destructive shell commands or prevent edits/deletion of protected files such as a database or `.env`.
- **Notifications:** notify you when a long task finishes.
- **Telemetry:** record lifecycle or subagent events for monitoring and workflow dashboards.
- **Workflow automation:** run repeatable setup or project-specific actions at session start or another relevant event.

#### Hook configuration: event, matcher, and command

- Hooks are configured in JSON settings, commonly the project's **`.claude/settings.json`** or a user-level Claude Code settings file. Project settings can be shared with the project; keep personal settings and secrets out of shared configuration.
- **Event:** selects when the hook is eligible to run, such as `PreToolUse` or `PostToolUse`.
- **Matcher:** narrows the event to relevant tools or conditions—for example, only match `Bash` calls for a command-safety check, or `Write`/`Edit` calls for formatting. Without a suitable matcher, a hook may run too often.
- **Command/action:** specifies what Claude Code runs when the event and matcher apply, such as a script that formats code or checks a command before execution. The script can use the event input and, for supported pre-tool hooks, allow or block the proposed tool call.
- For example, a `PreToolUse` hook can match shell commands, check for an attempt to delete a database, and block that operation before execution. A formatter hook can run after write/edit operations.
- A hook is a safeguard, not a substitute for backups, permissions, or review. Test hooks safely, keep matchers narrow, and verify event behavior for your installed version.

### 14. Claude Code Plugins 

#### Why plugins are useful: a team example

- Imagine Rahul, a senior data scientist at a fintech company who builds credit-risk models. He has personalized Claude Code around his specialist workflow, but teammates cannot easily reproduce it by manually copying instructions and configuration.
- Rahul's workflow combines domain-specific **EDA** and **feature-engineering skills**, a reusable **model-evaluation slash command**, **hooks** that flag risky data-science practices, and an **MCP connection** to the company's experiment tracker.
- Asking each teammate to copy skills, hook files, commands, and MCP configuration by hand is repetitive and error-prone. A plugin packages the workflow so it can be shared and installed as one unit, helping teammates start with consistent tools and practices.

#### What a plugin is

- A Claude Code plugin is a **folder/package of reusable components** that can be installed and shared together. It can bundle skills, custom slash commands, hooks, MCP server configuration, and agents.
- Plugins let a specialist or team distribute a repeatable, customized Claude Code workflow instead of asking every person to assemble and maintain each piece separately.
- Components can still be used individually; the plugin is useful when several pieces need to travel together or be installed consistently across projects/teammates.

#### Plugin folder structure

- The plugin root contains a **`.claude-plugin/`** directory with the required **`plugin.json`** manifest. The manifest identifies the plugin and can provide metadata such as its name, version, description, author, repository, and license. Without the manifest, it is not recognized as a valid plugin.
- Component folders/files sit alongside `.claude-plugin/` at the plugin root. Common locations include **`skills/`** for skill folders, **`hooks/`** for hook files, **`commands/`** for custom slash commands, **`.mcp.json`** for MCP server configuration, and **`agents/`** for subagent definitions.
- Keep each component's own files in its relevant folder; the manifest describes the package, while the component files define what it adds to Claude Code.

#### Marketplaces: discovering and installing plugins

- A **marketplace** is a catalog that lists plugins and where to obtain them. A plugin is an installable package; a marketplace helps people discover and install one or more plugins.
- A marketplace can be hosted in a Git repository and described by **`.claude-plugin/marketplace.json`**, which identifies the marketplace and its plugin entries. The marketplace catalog is separate from each plugin's own files and manifest.
- Claude Code provides Anthropic's official marketplace. Organizations and individuals can also publish **third-party marketplaces** for their teams or communities. Third-party sources must be added to Claude Code before their plugins can be discovered or installed.
- In a Claude Code session, open **`/plugin`** to browse the **Discover**, **Installed**, and **Marketplaces** areas. Add a marketplace through the UI or with **`/plugin marketplace add <source>`**; sources may include a GitHub repository, another Git repository, a local marketplace, or a hosted `marketplace.json`.
- After adding a marketplace, find a plugin in Discover and review what it provides before installing. The plugin may add skills, agents, hooks, MCP servers, or other components. Choose the appropriate install scope: user, project, or local.
- Review the source and permissions before installing third-party plugins. Plugins can execute hooks or connect to external services, so treat them like software dependencies and install only from sources you trust.

The general flow is: **choose a marketplace → add it if needed → discover and review a plugin → select an install scope → install and verify it**.



## Main Takeaway

Use Claude Code as a capable assistant—not an unchecked autopilot: provide relevant context, make requests precise, review its work, and verify changes before sharing them.

### Further References

1. [Learn AI Coding the Right Way (No Vibe Coding)](https://youtu.be/K_KIQA849cs)
2. [How to Setup Claude Code on your System](https://youtu.be/YjLF6jTyAVk)
3. [Slash Commands in Claude Code](https://youtu.be/eW9FADWxS1k)
4. [Making Code Changes using Claude Code](https://youtu.be/-Lt-ntUDj-g)
5. [Context Window Management in Claude Code](https://youtu.be/lN5tLx2_7HQ)
6. [Claude.md | Claude Code — The Most Important File](https://youtu.be/QzA12C5NsjU)
7. [Spec-Driven Development in Claude Code](https://youtu.be/AjKFApDdffA)
8. [Plan Mode in Claude Code | Ultraplan Mode in Claude Code](https://www.youtube.com/watch?v=yz-7Oczvg34)
9. [Claude Code Custom Slash Commands | Stop Repeating Prompts](https://www.youtube.com/watch?v=ep2P9hvmvzY)
10. [Claude Code Skills: Full Guide](https://www.youtube.com/watch?v=JN7QCdvJwwM)
11. [Claude SubAgents: Solve Context & Token Cost Problems](https://www.youtube.com/watch?v=aZCU_wTXwfo)
12. [Claude + MCP Explained](https://www.youtube.com/watch?v=Q38npqiDxMI)
13. [Hooks in Claude Code — Full Theory + Practical Use](https://www.youtube.com/watch?v=oo1oADOiVmM)
14. [Claude Code Plugins and Notes](https://www.youtube.com/watch?v=4lfcbeihdJk)
