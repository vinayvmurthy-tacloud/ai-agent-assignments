# AI Agent Assignments — Data Record Testing & Data Quality

This repository documents hands-on exercises completed for **agentic AI coding assistants** (**GitHub Copilot** in **VS Code** and **Claude Code**) applied to **Data Record Testing** and **Data Quality** checks using **Databricks** and **GitHub**.

## Tools & Environment
* **Editor & Assistants:** Visual Studio Code with GitHub Copilot (Agent mode) and Claude Code (`.mcp.json`, `CLAUDE.md`)
* **Data & Cloud Workspace:** Sample CSV files (`data/orders_sample.csv`, `data/customers_sample.csv`) and Databricks query/check scripts & reports
* **Version Control & Evidence:** GitHub repository with screenshots and reports saved under `evidence/`

## Assignments Overview
1. **Repeatable Workflow:** Built `.claude/commands/dq-check.md` and `.claude/skills/dq-check/SKILL.md` and ran checks across `data/orders_sample.csv` and `data/customers_sample.csv`, capturing data quality reports and screenshots in `evidence/`.
2. **Context Management with Subagents:** Created `config/pipeline_config.py` and `checks/check_orders.py` and verified subagent file discovery (`evidence/02-subagent-file-list.jpg`).
3. **Packaging a Skill (`SKILL.md`):** Added `.claude/skills/csv-null-and-duplicate-audit/SKILL.md` and tested automatic natural-language triggering (`evidence/03-skill-auto-triggered.jpg`).
4. **Enforcing Standards Automatically:** Configured `.claude/instructions/python-data.instructions.md` and `CLAUDE.md`, and generated `utils/clean_strings.py` and `utils/parse_dates.py` (`evidence/04-standards-request-1.jpg`, `evidence/04-standards-request-2.jpg`).
5. **Agentic Loop Discipline:** Created `src/calculator.py` and `tests/test_calculator.py` and verified reproduce-first diagnosis, fix application, and test verification (`evidence/05-agentic-loop-verified.jpg`).
6. **Live Data Grounding via MCP & Databricks:** Configured `.mcp.json` and Databricks query/check scripts (`query_databricks_schema.py`, `query_live_schema.py`, `query_payment_records.py`, `query_payment_records_v2.py`, `query_payment_rest.py`, `dq_check_payment_live.py`, `dq_check_payment_records_final.py`, `find_tables.py`, `get_warehouse_id.py`) along with summary markdown reports and evidence screenshots (`evidence/Assignment 6 - Live Data Grounding via MCP-Inspecting Live Records-Schema.jpg`).  Reports can be traversed from INDEX.md file.

## Repository Structure
* `.claude/commands/dq-check.md` and `.claude/skills/` — Reusable commands and skills (`csv-null-and-duplicate-audit`, `dq-check`)
* `.claude/instructions/python-data.instructions.md` and `CLAUDE.md` — Coding standards and project instructions
* `.mcp.json` — MCP server configuration
* `config/pipeline_config.py` and `checks/check_orders.py` — Configuration and order check files
* `data/orders_sample.csv` and `data/customers_sample.csv` — Sample CSV datasets
* `src/calculator.py`, `tests/test_calculator.py`, `utils/clean_strings.py`, and `utils/parse_dates.py` — Python implementation and test files
* `find_tables.py`, `get_warehouse_id.py`, `query_*.py`, and `dq_check_payment_*.py` — Databricks discovery, query, and record-check scripts
* `DATABRICKS_LIVE_SUMMARY.md`, `DATABRICKS_SCHEMA_REPORT.md`, `INDEX.md`, `LIVE_DQ_CHECK_RESULTS.md`, `QUICK_REFERENCE.md`, and `VERIFICATION_REPORT.md` — Generated reference and verification reports
* `evidence/` — Screenshots (`*.jpg`) and check output files (`DQ_Check_Customers_Sample`, `DQ_Check_Orders_Sample`)
