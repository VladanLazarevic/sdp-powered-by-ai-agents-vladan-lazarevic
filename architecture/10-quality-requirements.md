# Chapter 10: Quality Requirements

## 10.1 Quality Tree

```
Quality
├── Correctness
│   ├── Rover never moves outside plateau boundary
│   └── Rover never moves onto an obstacle
├── Testability
│   ├── Domain tests run with plain pytest (no AWS)
│   └── Full test suite completes in < 5 seconds locally
├── Extensibility
│   ├── New command type requires no change to existing code
│   └── New plateau shape requires no change to Rover aggregate
├── Observability
│   ├── Every command outcome is logged (executed / blocked)
│   └── MissionCompleted event carries full audit payload
└── Scalability
    ├── API scales to zero when idle
    └── No provisioned capacity required
```

## 10.2 Quality Scenarios

### QS-01 — Correctness: Boundary enforcement
| | |
|-|-|
| **Stimulus** | Rover at `(4, 4)` on a 5×5 plateau receives command `M` facing North. |
| **Response** | Command is skipped; rover remains at `(4, 4) N`. |
| **Measure** | 100% of boundary-violation commands are blocked; zero exceptions raised. |

### QS-02 — Correctness: Obstacle enforcement
| | |
|-|-|
| **Stimulus** | Rover at `(1, 1)` receives command `M` facing North; obstacle at `(1, 2)`. |
| **Response** | Command is skipped; rover remains at `(1, 1) N`. |
| **Measure** | 100% of obstacle-collision commands are blocked; zero exceptions raised. |

### QS-03 — Testability: Local test execution
| | |
|-|-|
| **Stimulus** | Developer runs `pytest` on a clean machine with no AWS credentials. |
| **Response** | All domain and application tests pass. |
| **Measure** | Full domain + application test suite completes in < 1 second. |

### QS-04 — Extensibility: New command type
| | |
|-|-|
| **Stimulus** | A new command `B` (move backward) must be added. |
| **Response** | Developer implements a new `BackwardCommand` class and registers it. |
| **Measure** | Zero changes to `Rover`, `Plateau`, or `MissionService`. |

### QS-05 — Observability: Command audit
| | |
|-|-|
| **Stimulus** | A mission with 5 commands is submitted; 2 are blocked. |
| **Response** | CloudWatch Logs contain one structured JSON record per command with `outcome: executed` or `outcome: blocked`. |
| **Measure** | All 5 commands appear in logs within 60 seconds of mission completion. |

### QS-06 — Scalability: Scale to zero
| | |
|-|-|
| **Stimulus** | No missions submitted for 15 minutes. |
| **Response** | Zero Lambda instances running; zero DynamoDB read/write capacity consumed. |
| **Measure** | AWS bill for idle period is $0.00. |
