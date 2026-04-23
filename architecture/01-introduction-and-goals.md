# Chapter 1: Introduction and Goals

## 1.1 Requirements Overview

The Mars Rover simulator controls a rover on a rectangular plateau on Mars.

**Core behaviour:**
- The rover is initialised with a position `(x, y)`, a cardinal direction `(N, S, E, W)`, and a plateau map that may contain obstacles.
- It accepts a sequence of commands:
  - `L` — turn left (90°)
  - `R` — turn right (90°)
  - `M` — move one step forward in the current direction
- If a move would cross the plateau boundary or land on an obstacle, the command is ignored and the rover stays in place.
- After processing all commands the rover reports its final position and direction.

## 1.2 Quality Goals

| Priority | Quality Goal | Motivation |
|----------|-------------|------------|
| 1 | **Correctness** | The rover must never move outside the plateau or onto an obstacle. |
| 2 | **Testability** | All domain logic must be unit-testable in isolation (PyTest). |
| 3 | **Extensibility** | New command types or plateau shapes should require minimal change. |
| 4 | **Observability** | Every command and its outcome (executed / blocked) must be traceable. |
| 5 | **Scalability** | The API must scale to zero when idle (serverless). |

## 1.3 Stakeholders

| Role | Expectation |
|------|-------------|
| **Mission Controller** | Submit rover missions and retrieve final positions via an HTTP API. |
| **Developer** | Clear domain model, fast feedback loop via PyTest, easy local execution. |
| **Ops / Platform** | Zero-maintenance infrastructure; pay-per-use cost model on AWS. |
