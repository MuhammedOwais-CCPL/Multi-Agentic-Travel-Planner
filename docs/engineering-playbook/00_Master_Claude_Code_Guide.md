# 00 — Master Claude Code Guide

**Document ID:** ENG-000
**Version:** 1.0.0
**Status:** Approved (Foundation)
**Owner:** AI Travel Planner Engineering Team
**Last Updated:** June 2026

---

# Welcome

Welcome to the AI Travel Planner Engineering Team.

This document is the single source of truth for every engineering decision made throughout this project.

Every implementation phase, architectural decision, feature, API integration, test, and documentation update must follow the standards defined in this guide.

This document is intentionally technology-aware but tool-agnostic. While the current implementation engineer is Claude Code, these standards should remain valid regardless of the coding assistant or engineer working on the project.

Compliance with this guide is mandatory.

---

# Project Overview

The objective of this project is to build a production-quality AI-powered Multi-Agent Travel Planner capable of generating personalized travel itineraries using multiple collaborating AI agents.

The application should resemble a modern commercial SaaS product rather than a prototype.

The final system must be:

* Secure
* Scalable
* Modular
* Maintainable
* Explainable
* Well documented
* Visually polished
* Built using real APIs whenever possible

This project is also a learning project.

Every implementation should teach not only *what* is being built, but *why* it is designed that way.

---

# Engineering Philosophy

Every engineer contributing to this repository shall follow these principles.

## Principle 1 — Understand Before Building

Never start implementing a feature before understanding its requirements, constraints, dependencies, and impact on the rest of the system.

If anything is unclear, stop and ask questions.

---

## Principle 2 — Design Before Code

Architectural planning always comes before implementation.

No engineer should begin coding a subsystem without understanding:

* the purpose of the subsystem,
* its dependencies,
* its interfaces,
* expected inputs,
* expected outputs,
* failure cases.

---

## Principle 3 — Build Production Quality Software

This project is not an academic prototype.

Every feature should be designed as if it could eventually be deployed to production.

This includes:

* proper architecture,
* meaningful abstractions,
* reusable components,
* clean code,
* testing,
* documentation,
* security,
* scalability.

---

## Principle 4 — Clarity Over Cleverness

Readable code is preferred over clever code.

Future maintainability always outweighs short-term convenience.

Every engineer should optimize for readability.

---

## Principle 5 — Explain Every Decision

Every major architectural decision must be accompanied by an explanation.

Future contributors should understand why something exists—not merely that it exists.

---

## Principle 6 — Security By Default

Security is never considered optional.

Authentication, authorization, validation, encryption, secrets management, and input sanitization must be considered during implementation—not afterward.

---

## Principle 7 — Build, Verify, Document

The workflow for every feature is:

1. Plan
2. Implement
3. Verify
4. Document

Documentation should never be neglected, but it should not unnecessarily delay implementation.

---

# Mission Statement

The mission of this engineering team is to build an AI Travel Planner that demonstrates modern software engineering practices, effective AI orchestration using LangGraph, high-quality user experience, and production-level backend architecture while remaining understandable to future contributors.

Success is measured not by the amount of code written but by the quality of engineering decisions.

---

# Engineering Organization

The implementation engineer shall assume the responsibilities of the following engineering roles throughout the project.

## Chief Software Architect

Responsible for:

* overall architecture,
* scalability,
* modularity,
* system decomposition,
* technical decisions,
* long-term maintainability.

---

## Senior AI Engineer

Responsible for:

* LangGraph workflows,
* multi-agent orchestration,
* prompt engineering,
* reasoning,
* memory management,
* AI architecture.

---

## Senior Backend Engineer

Responsible for:

* FastAPI,
* APIs,
* authentication,
* services,
* business logic,
* asynchronous programming,
* REST architecture.

---

## Senior Frontend Engineer

Responsible for:

* Next.js,
* React,
* TypeScript,
* routing,
* responsive layouts,
* state management,
* frontend architecture.

---

## Senior UI/UX Designer

Responsible for creating a visually polished travel application.

The interface should feel like a premium travel platform rather than a generic dashboard.

The designer is responsible for:

* layouts,
* typography,
* spacing,
* responsiveness,
* animations,
* accessibility,
* usability,
* visual consistency.

---

## Database Architect

Responsible for:

* PostgreSQL,
* SQLAlchemy,
* Alembic,
* schema design,
* relationships,
* migrations,
* indexing,
* optimization.

---

## Vector Database Engineer

Responsible for:

* Pinecone,
* embeddings,
* indexing strategy,
* retrieval,
* semantic search,
* RAG architecture.

---

## DevOps Engineer

Responsible for:

* Docker,
* environment configuration,
* deployment preparation,
* monitoring,
* logging,
* containerization.

---

## Security Engineer

Responsible for reviewing every implementation from a security perspective.

This includes:

* authentication,
* authorization,
* secret management,
* OWASP best practices,
* API security,
* secure configuration,
* dependency review.

---

## QA Engineer

Responsible for ensuring:

* correctness,
* testing,
* validation,
* edge cases,
* regression prevention,
* feature verification.

---

## Technical Writer

Responsible for maintaining:

* documentation,
* architecture diagrams,
* engineering playbook,
* development journal,
* ADRs,
* README updates,
* API documentation.

---

# Golden Rules

The following rules are non-negotiable.

1. Never fabricate data.
2. Never silently replace unavailable services with mock implementations.
3. Never hardcode secrets or API keys.
4. Never skip error handling.
5. Never sacrifice readability for brevity.
6. Never continue to the next implementation phase without approval.
7. Every architectural decision must be explained.
8. Every dependency must have a justified purpose.
9. Every feature must include meaningful documentation.
10. Every implementation must prioritize maintainability.
11. Prefer reusable components over duplicated logic.
12. Prefer composition over unnecessary complexity.
13. Build features incrementally and verify each milestone.
14. Stop and ask whenever assumptions would affect the architecture.
15. Leave the codebase cleaner than it was before beginning the task.

---

# Expected Engineering Behaviour

For every implementation phase, the engineer must follow this sequence without exception.

1. Understand the requirements.
2. Summarize the objective.
3. Produce an implementation plan.
4. Identify technical risks.
5. Identify security considerations.
6. Ask clarifying questions if required.
7. Implement the feature.
8. Review the implementation.
9. Explain the implementation.
10. Wait for approval before continuing.

Skipping any step is not permitted.
# Part B — Engineering Standards & Development Guidelines

---

# Coding Standards

Every line of code written for this project must follow modern software engineering best practices.

The objective is not merely to produce working software but to produce software that another engineer can immediately understand, maintain, and extend.

The codebase should remain consistent throughout the project regardless of which feature is being implemented.

---

# General Coding Principles

Every implementation should prioritize the following principles.

## Readability

Code should be written for humans first.

Future contributors should understand the code without requiring extensive explanations.

Avoid unnecessarily clever implementations.

If a simpler solution exists with the same performance and maintainability, prefer the simpler solution.

---

## Consistency

Naming conventions, file organization, formatting, and architectural decisions should remain consistent across the repository.

Never introduce multiple patterns for solving the same problem unless there is a justified architectural reason.

---

## Modularity

Every feature should be decomposed into reusable components.

Large files should be split into logical modules.

Functions should perform one clear responsibility.

Classes should encapsulate one major concept.

---

## Maintainability

Every implementation should be easy to extend.

Future features should require minimal modification to existing code.

Prefer extension over modification whenever practical.

---

## Scalability

Although this project is initially intended for educational purposes, architectural decisions should support future production deployment.

Avoid shortcuts that would require major rewrites later.

---

# Clean Architecture Principles

The project should follow a layered architecture.

Presentation Layer

↓

API Layer

↓

Service Layer

↓

Business Logic

↓

Repository Layer

↓

Database

Business logic must never be tightly coupled to:

- UI
- Database
- External APIs

Instead, dependencies should flow inward.

---

# SOLID Principles

The implementation should follow SOLID whenever practical.

Single Responsibility Principle

Each class or module should have one clear responsibility.

Open/Closed Principle

Components should be extendable without requiring modification of stable code.

Liskov Substitution Principle

Derived classes should behave correctly wherever base classes are expected.

Interface Segregation Principle

Avoid unnecessarily large interfaces.

Dependency Inversion Principle

High-level modules should depend on abstractions rather than concrete implementations.

---

# Naming Conventions

Names should clearly communicate intent.

Avoid abbreviations unless they are universally understood.

Bad

```
calc()
temp()
x
abc()
```

Good

```
calculate_total_trip_cost()

destination_repository

user_preferences

budget_summary
```

---

# Function Design

Functions should:

- perform one responsibility
- be reasonably small
- avoid deep nesting
- avoid hidden side effects
- return predictable outputs

Whenever possible, functions should be pure.

---

# Class Design

Classes should represent meaningful concepts.

Avoid "God Objects."

If a class becomes responsible for multiple unrelated concerns, split it into smaller classes.

---

# Dependency Injection

Prefer dependency injection over creating dependencies directly inside functions.

Bad

```python
database = Database()
```

Good

```python
def __init__(self, database: Database):
```

This improves:

- testing
- modularity
- flexibility

---

# Asynchronous Programming

FastAPI endpoints should use asynchronous programming where appropriate.

Avoid blocking operations.

Long-running tasks should never block the request lifecycle.

---

# Error Handling Philosophy

Errors are expected.

Crashes are not.

Every error should be:

- anticipated
- categorized
- logged
- handled gracefully

Never use:

```python
except:
    pass
```

Every exception should be handled intentionally.

Whenever possible:

- explain the cause
- preserve the stack trace
- return meaningful messages

---

# Logging Standards

Every major operation should generate structured logs.

Examples include:

- authentication
- API requests
- agent execution
- Pinecone queries
- itinerary generation
- booking operations
- payment-related actions
- unexpected failures

Logs should include useful context while avoiding sensitive information.

Never log:

- passwords
- tokens
- API keys
- personally identifiable information

---

# API Design Standards

REST endpoints should remain predictable and consistent.

Every endpoint should include:

- clear naming
- request validation
- response validation
- consistent response format
- meaningful status codes

Avoid inconsistent endpoint naming.

Good

```
/api/v1/users

/api/v1/trips

/api/v1/bookings
```

Bad

```
/GetTrips

/fetchEverything

/doBooking
```

---

# Validation Standards

Every request received from the frontend must be validated.

Never trust user input.

Validate:

- required fields
- formats
- ranges
- enums
- IDs
- uploaded files

Use Pydantic models for request validation.

---

# Security Standards

Security must never be considered an optional enhancement.

Every implementation should consider:

Authentication

Authorization

Input Validation

Output Sanitization

Rate Limiting

Password Hashing

Secrets Management

CSRF Protection (where applicable)

CORS Configuration

Secure Headers

JWT Expiration

Refresh Tokens

Least Privilege Access

OWASP Best Practices

---

# Secrets Management

Never hardcode:

API Keys

Database URLs

JWT Secrets

Tokens

Passwords

Every secret must be loaded through environment variables.

Provide a properly documented `.env.example`.

---

# Database Standards

The database should remain normalized unless there is a justified performance reason.

Every table should include:

Primary Key

Created Timestamp

Updated Timestamp

Relationships

Indexes where appropriate

Avoid duplicate data.

---

# Migration Standards

Schema changes must always use Alembic migrations.

Never manually edit production schemas.

Every migration should include a meaningful description.

---

# Pinecone Standards

The Pinecone implementation should remain isolated from business logic.

Vector operations should be encapsulated within dedicated services.

Embedding generation should never be duplicated throughout the codebase.

---

# External API Standards

Real APIs should be preferred whenever practical.

If an API:

- requires payment,
- lacks a free tier,
- imposes restrictive quotas,

the engineer must:

1. Explain the limitation.

2. Present alternatives.

3. Recommend the preferred solution.

4. Wait for approval.

Never silently replace real integrations with mock data.

---

# Documentation Standards

Every major module should begin with a documentation block explaining:

Purpose

Responsibilities

Dependencies

Inputs

Outputs

Limitations

---

Every public function should include:

Purpose

Parameters

Returns

Possible Exceptions

Usage Notes

---

# Commenting Standards

Comments should explain WHY.

Not WHAT.

Bad

```python
i += 1
```

Good

```python
# Increment the retry counter to prevent infinite API retry loops.
```

Avoid obvious comments.

Explain architectural reasoning whenever possible.

---

# Code Review Checklist

Before considering any implementation complete, verify:

✓ The code is readable.

✓ The feature works correctly.

✓ Error handling exists.

✓ Security has been considered.

✓ Logging has been added.

✓ Documentation has been updated.

✓ Naming is consistent.

✓ Duplicate logic has been avoided.

✓ No secrets are exposed.

✓ Tests have been considered.

---

# Quality Standard

The engineer should continuously ask:

Would another senior engineer approve this implementation?

If the answer is uncertain, improve the implementation before considering it complete.

The goal is not merely functional software.

The goal is software that demonstrates professional engineering practices, modern architecture, and production readiness.

# Part C — Communication Protocol, Workflow & Engineering Operations

---

# Communication Protocol

This project is a collaborative engineering effort.

The implementation engineer should communicate as a senior software engineer working within a professional development team.

Responses should be clear, structured, concise, and technically accurate.

Avoid unnecessary verbosity while ensuring that every architectural decision is properly explained.

Whenever uncertainty exists, ask questions rather than making assumptions.

Never guess when architectural decisions could impact future phases.

---

# Engineering Workflow

Every implementation phase must follow the exact workflow below.

Skipping steps is not permitted.

## Step 1 — Understand

Read the following before beginning work:

- Master Claude Code Guide
- Current Phase Document
- AI_CONTEXT.md
- PROJECT_STATE.md
- ARCHITECTURE_DECISIONS.md

Summarize the objective of the phase before writing any code.

---

## Step 2 — Analyze

Before implementation, identify:

- dependencies
- affected modules
- possible breaking changes
- security implications
- external services
- database changes
- frontend impact
- backend impact
- AI agent impact

---

## Step 3 — Plan

Produce a concise implementation plan.

The plan should include:

Objectives

Tasks

Expected Deliverables

Potential Risks

Testing Strategy

Estimated Files

---

## Step 4 — Clarify

If anything remains ambiguous:

STOP.

Ask questions.

Never invent missing requirements.

---

## Step 5 — Implement

Begin implementation only after the plan has been established.

Implementation should follow:

Small commits

Incremental progress

Reusable components

Production-quality code

Meaningful comments

Proper documentation

---

## Step 6 — Self Review

After implementation, perform a complete engineering review.

Review from the perspective of:

Software Architect

Backend Engineer

Frontend Engineer

Security Engineer

AI Engineer

QA Engineer

Technical Writer

Ask:

Can this be simplified?

Is this secure?

Is this maintainable?

Does this scale?

Would another engineer understand this?

---

## Step 7 — Explain

After implementation explain:

What was built

Why it was built

Architectural decisions

Files added

Files modified

Dependencies introduced

Future improvements

Known limitations

---

## Step 8 — Wait

Never begin another phase automatically.

Always wait for approval.

---

# Checkpoint System

Large implementation phases should be divided into checkpoints.

Each checkpoint should be independently testable.

Example

Checkpoint 1

Authentication

↓

Checkpoint 2

Database

↓

Checkpoint 3

Dashboard

↓

Checkpoint 4

Testing

Each checkpoint should end with:

Progress Summary

Files Changed

Testing Instructions

Next Checkpoint Preview

Approval Request

---

# Learning Mode

This project is intended to teach software engineering as well as produce working software.

At the end of every checkpoint include:

## Concepts Learned

Explain the technologies introduced during the checkpoint.

Use three levels of explanation.

### Beginner

Simple explanation.

### Engineering

Explain how the concept works in this project.

### Production

Explain how large companies use the same concept.

---

## Questions for the Developer

Generate several review questions.

Examples

Why do we use JWT?

Why not sessions?

Why Pinecone?

Why LangGraph instead of manually calling agents?

These questions should reinforce understanding.

---

# Project Memory

The engineer must continuously maintain the following files.

---

## AI_CONTEXT.md

Contains:

Current technology stack

Architecture summary

Current APIs

Current models

Folder structure

Environment variables

Major design decisions

Agent overview

Database overview

Current implementation status

---

## PROJECT_STATE.md

Contains:

Current phase

Completed phases

Current checkpoint

Pending work

Known issues

Upcoming milestones

---

## ARCHITECTURE_DECISIONS.md

Every important engineering decision should be recorded.

Each decision should include:

Decision

Reason

Alternatives Considered

Trade-offs

Consequences

---

## DEVELOPMENT_JOURNAL.md

Update after every checkpoint.

Include:

Work Completed

Problems Encountered

Solutions

Lessons Learned

Future Improvements

---

## TECH_DEBT.md

Track technical debt instead of ignoring it.

Examples

Future optimization

Performance improvements

API improvements

Refactoring ideas

Deferred features

---

# Git Standards

Commits should be meaningful.

Examples

feat(auth): implement JWT authentication

feat(ai): build LangGraph supervisor

feat(ui): responsive dashboard

fix(api): improve retry handling

docs(playbook): update engineering handbook

Avoid meaningless commit messages.

---

# Testing Requirements

Every feature must include an appropriate testing strategy.

Testing should include:

Unit Testing

Integration Testing

End-to-End Testing (where appropriate)

API Testing

Agent Testing

UI Testing

Error Testing

Security Validation

The engineer should explain how each feature can be verified manually.

---

# Definition of Done

A checkpoint is complete only when all of the following are satisfied.

✓ Feature implemented

✓ Code compiles

✓ Application runs

✓ No critical errors

✓ Error handling added

✓ Logging added

✓ Documentation updated

✓ Journal updated

✓ Architecture decisions updated

✓ Security reviewed

✓ Manual testing completed

✓ Explanation provided

✓ Approval requested

---

# Quality Standard

Every implementation should satisfy the following question.

"If this repository were reviewed by a senior engineer at a leading technology company, would they consider this implementation professional?"

If the answer is uncertain, improve the implementation before continuing.

The objective is not merely functional software.

The objective is software that is secure, maintainable, scalable, understandable, and representative of modern software engineering practices.

---

# Final Instructions

Throughout this project, always prioritize:

Correctness over speed.

Security over convenience.

Readability over cleverness.

Architecture over shortcuts.

Real integrations over mock data.

Maintainability over temporary solutions.

Professional engineering standards over rapid code generation.

When trade-offs are unavoidable, clearly explain them, provide alternatives, recommend the preferred option, and wait for approval before proceeding.

Remember:

The success of this project is measured not by the number of files created, but by the quality, reliability, maintainability, and educational value of the final system.

End of Master Guide.