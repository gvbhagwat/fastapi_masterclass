# 🚀 FastAPI Masterclass: System Design to LLD

**Problem Statement**: Design a Scalable User Management System.

This course follows a structured **System Design Interview** flow that transitions into **Low-Level Design (LLD)** and **Implementation**.

---

## 🗺️ Course Map

### Phase 1: System Design (The "Interview")
*   **[Module 00: Problem & Requirements](./00_problem_and_requirements/README.md)**
    *   *Start Here!* Define FRs, NFRs, and Latency targets.
*   **[Module 01: Core Entities & API](./01_entities_and_api/README.md)**
    *   Identify Nouns (User, Lead) and define REST Interface.
*   **[Module 02: Data Flow & HLD](./02_data_flow_and_hld/README.md)**
    *   Trace the data path. Draw the Architecture.

### Phase 2: Deep Dives (The "Expertise")
*   **[Module 03: Security Deep Dive](./03_security_deep_dive/README.md)**
    *   RBAC, OWASP, Before/After Security fixes.
*   **[Module 04: Data Structures & Performance](./04_data_structures_deep_dive/README.md)**
    *   Indexes, Caching, Before/After Performance fixes.

### Phase 3: LLD & Implementation (The "Code")
*   **[User Service](./user-service/README.md)**
    *   The actual production code implementing the design.
    *   Contains `src/`, `tests/`, `Dockerfile`.

---

## 🎯 How to Use
1.  **Read Module 00**: Understand *what* we are building.
2.  **Read Module 01 & 02**: Understand *how* it connects.
3.  **Study Module 03 & 04**: Learn *why* it's secure and fast.
4.  **Code in `user-service/`**: Implement the LLD.

---

## ⚡ Before & After Examples
Look for these sections in the modules to see the impact of good design:
*   **Security**: IDOR vs RBAC (Module 03)
*   **Performance**: Scan vs Index (Module 04)
*   **Architecture**: Monolith vs Async (Module 02)
