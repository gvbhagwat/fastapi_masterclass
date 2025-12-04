# 📖 Deep Dive Series: Building the Ultimate User Service

**From 10K to 1 Billion Users**

This "book" documents the journey of building, scaling, and securing a production-grade User Service. It is structured as a progressive guide.

---

## 📚 Table of Contents

### Phase 1: The Foundation
*   **[Chapter 1: Basic Authentication](./chapter_01_basic_auth/README.md)** ✅
    *   Phone-first Auth (E.164)
    *   JWT Implementation (Access + Refresh)
    *   RBAC Basics (Enum-based)
    *   MongoDB Schema & Indexes

### Phase 2: Advanced Security (Planned)
*   **[Chapter 2: Multi-Factor Authentication (MFA)](./chapter_02_mfa/README.md)** 🚧
    *   Integrating AWS Cognito / Auth0
    *   OAuth 2.0 & OIDC Protocols
*   **[Chapter 3: Single Sign-On (SSO)](./chapter_03_sso/README.md)** 🚧
    *   Enterprise SSO (SAML/OIDC)
    *   Account Linking & JIT Provisioning

### Phase 3: Hyper-Scale Architecture
*   **[Chapter 4: The Billion-User Architecture](./chapter_04_scale_arch/README.md)** ✅
    *   *Formerly "Comprehensive Auth Guide"*
    *   Architecture for 1B users
    *   Sharding & Caching Strategies
*   **[Chapter 5: Performance Deep Dive](./chapter_05_performance/README.md)** 🚧
    *   Bloom Filters (Code Implementation)
    *   Redis Clustering

---

## 📎 Appendix: Technical Deep Dives

Standalone articles that support the main chapters.

*   **Authorization**
    *   [Zanzibar Explained: Google's ReBAC](./appendix/zanzibar_explained.md)
    *   [The Permissions Debate: OOP vs Database](./appendix/permissions_debate.md)

*   **Architecture & Internals**
    *   [FastAPI Internals](./appendix/fastapi_internals.md)
    *   [Microservice Boundaries](./appendix/microservice_boundaries.md)
    *   [Rate Limiting Strategies](./appendix/rate_limiting.md)

*   **Database**
    *   [MongoDB vs Postgres](./appendix/mongodb_vs_postgres.md)
