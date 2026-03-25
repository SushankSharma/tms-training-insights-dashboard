# Section 6 — Current System Architecture

**Document:** Business Requirements Document — Manual Grading Fallback Module  
**Project:** IndiGo Training Management System (TMS)  
**Prepared by:** AEPL Development Team  
**Status:** Draft

---

## Table of Contents

- [6.1 Purpose of This Section](#61-purpose-of-this-section)
- [6.2 The Two Systems — AIMS and TMS](#62-the-two-systems--aims-and-tms)
- [6.3 AIMS Data Feeds — What TMS Receives](#63-aims-data-feeds--what-tms-receives)
- [6.4 TMS Internal Architecture — The Three Core Entities](#64-tms-internal-architecture--the-three-core-entities)
- [6.5 The Automated Mapping Flow — How It Works Today](#65-the-automated-mapping-flow--how-it-works-today)
- [6.6 Where It Breaks — The Five Root Causes](#66-where-it-breaks--the-five-root-causes)
- [6.7 The Existing Code Landscape](#67-the-existing-code-landscape)
- [6.8 The Gap — Stated Precisely](#68-the-gap--stated-precisely)
- [6.9 The 30-Minute Refresh Cycle](#69-the-30-minute-refresh-cycle)
- [6.10 Current Workaround](#610-current-workaround)
- [6.11 Section Summary](#611-section-summary)

---

## 6.1 Purpose of This Section

This section documents the current architecture of IndiGo's Training Management System (TMS) as it exists today — before any proposed changes are introduced. It serves as the authoritative baseline from which the proposed Manual Grading Fallback Module will be designed and evaluated.

This section is written for three distinct audiences:

1. **Business stakeholders** who need to understand what the system currently does and why problems arise, without requiring technical background.
2. **The AEPL development team** who need precise technical details of the data flows, entity structures, and failure points to design the solution.
3. **New team members and auditors** who need a complete, self-contained reference to understand the system landscape without relying on institutional memory.

---

## 6.2 The Two Systems — AIMS and TMS

IndiGo's training operations are managed by two distinct systems that work in tandem. **AIMS** (Airline Information Management System) is the operational backbone of crew and flight management — it handles crew scheduling, training event planning, roster management, and flight operations. **TMS** (Training Management System) is the dedicated platform for training records and compliance — it manages grading and assessment, compliance tracking, and curriculum management.

These two systems are not the same, are not owned by the same vendor, and were not designed together. AIMS sends training schedule data to TMS every 30 minutes, providing TMS with the information it needs to generate grading forms for upcoming training events.

```mermaid
flowchart LR
    subgraph AIMS["AIMS — Airline Information Management System"]
        direction TB
        A1[Crew Scheduling]
        A2[Training Event Planning]
        A3[Roster Management]
        A4[Flight Operations]
    end

    subgraph TMS["TMS — Training Management System"]
        direction TB
        T1[Training Records]
        T2[Grading and Assessment]
        T3[Compliance Tracking]
        T4[Curriculum Management]
    end

    AIMS -->|"Sends training schedule data every 30 minutes"| TMS

    style AIMS fill:#e3f2fd,stroke:#2196f3,color:#000
    style TMS fill:#c8e6c9,stroke:#4caf50,color:#000
```

| System | Owned By | Purpose | Role in Training |
|--------|----------|---------|-----------------|
| AIMS | Vendor-managed (third party) | Manages crew scheduling, flight planning, and training event logistics | Decides who trains, when, where, on which aircraft, and what type of training |
| TMS | AEPL (IndiGo's vendor) | Manages training records, grading forms, compliance tracking, and curriculum configuration | Records the outcome — grading, scores, competency assessment, regulatory compliance |

---

## 6.3 AIMS Data Feeds — What TMS Receives

TMS receives two separate data feeds from AIMS — one for **SIM/Ground** training events and one for **LINE** (route flying) events. Both feeds already exist and are operational. Each feed pushes a snapshot of relevant scheduling data into the TMS cache every 30 minutes.

```mermaid
flowchart TD
    AIMS[AIMS — Source of Truth]

    AIMS --> SIM["Feed 1: SIM/Ground Events<br/>(Simulator and ground training sessions)"]
    AIMS --> LINE["Feed 2: LINE Events<br/>(Route flying and line checks)"]

    SIM -->|"Every 30 minutes"| TMS_CACHE["TMS Cache<br/>(Staging area for incoming AIMS data)"]
    LINE -->|"Every 30 minutes"| TMS_CACHE

    style AIMS fill:#e3f2fd,stroke:#2196f3,color:#000
    style SIM fill:#fff3e0,stroke:#ff9800,color:#000
    style LINE fill:#fff3e0,stroke:#ff9800,color:#000
    style TMS_CACHE fill:#c8e6c9,stroke:#4caf50,color:#000
```

### Feed 1 — SIM/Ground Events

| Field | Example | Description |
|-------|---------|-------------|
| Schedule Time | 01-MAR-2026 (02:30-07:30) | Date with start and end time of the SIM session |
| Status | Pending | Current status of the event |
| Trainer ID | 1279 | Numeric identifier of the assigned trainer |
| Trainer Name | JAIN RAHUL | Full name of the trainer |
| Trainer Duty Code | SMC | Trainer's duty type (SMC = Simulator Check, SMT = Simulator Training) |
| Trainee ID | 61047 | Numeric identifier of the trainee |
| Trainee Name | BHISE SAHIL PRADIP | Full name of the trainee |
| Trainee Duty Code | IRPC | The AIMS operational code — this is what trainers know and work with |
| Curriculum | S FD IRPC 1 | AIMS curriculum identifier |
| Lesson | Proficient CHECK | AIMS lesson name |
| SchCode | SMC | Schedule code |
| Device | AIRBUS S56_86 | Simulator device identifier — used to infer aircraft type |

**Key observations:**

- There is no direct "Aircraft Type" field — aircraft type must be inferred from the Device name (e.g., "AIRBUS S56_86" implies A320 family)
- The Trainee Duty Code (e.g., IRPC, HPBS, PBS) is the primary operational code that trainers use daily — this is what they recognise and refer to
- One SIM session can have multiple trainees — each trainee appears as a separate row with the same Trainer ID and Schedule Time

### Feed 2 — LINE Events

| Field | Example | Description |
|-------|---------|-------------|
| Sch.Dep Duty Date | 03-MAR-26 (21:00) | Scheduled departure date and time |
| Arr Duty Date | 03-MAR-26 (23:45) | Scheduled arrival date and time |
| Act.Dep Date | 03-MAR-26 (20:45) | Actual departure (populated after flight departs) |
| Act.Arr Date | 03-MAR-26 (23:24) | Actual arrival (populated after flight lands) |
| Status | Completed | Current status |
| Dep Airport | VIDP | Departure airport ICAO code (VIDP = Delhi) |
| Arr Airport | VOMM | Arrival airport ICAO code (VOMM = Chennai) |
| Tail Number | VTIWV | Aircraft registration |
| Ac Type | 321 | Aircraft type — provided directly (unlike SIM feed) |
| Trip Code | 4680 | AIMS trip identifier |
| Trainer ID | 71335 | Numeric identifier of the assigned trainer |
| Trainer Name | AGNIHOTRI PURUSHARTH | Full name |
| Trainee ID | 33051 | Numeric identifier of the trainee |
| Trainee Name | TANEJA GEET | Full name |
| Course | L FO CUG 108 | AIMS course identifier |
| Training Type | a | The AIMS operational code for LINE events |

**Key observations:**

- Aircraft Type is provided directly in the LINE feed (unlike SIM where it must be inferred from the Device field)
- Training Type (e.g., a, b, cca) is the LINE equivalent of SIM's Trainee Duty Code — it is the operational identifier the trainer works with
- Both scheduled and actual departure/arrival times are provided — actual times may be empty if the flight has not yet departed or arrived
- One trainer-trainee pair can have multiple sectors on the same day (outbound and return flights), each appearing as a separate row

---

## 6.4 TMS Internal Architecture — The Three Core Entities

TMS organises training content in a strict four-level hierarchy: **Curriculum → Lesson → Grading Form Template → Task Items**. Understanding this hierarchy is essential to understanding both how the automated mapping works and where it fails.

```mermaid
flowchart TD
    CURR["CURRICULUM<br/>---<br/>ID: 1100<br/>Description: A320 PBS Recurrent<br/>Abbreviation: S FD IRPC<br/>Aircraft: A320<br/>Prerequisites: Defined here"]

    LESS["LESSON<br/>---<br/>ID: 1534115<br/>Abbreviation: A320 PBS<br/>Device Type: Full Flight Simulator<br/>Duration: 04:00<br/>AIMS Code: IOPC32 OPC23<br/>Form: PBS<br/>Form Template: PBS Form"]

    FORM["GRADING FORM TEMPLATE<br/>---<br/>Template Name: PBS Form<br/>Template Description: 40<br/>Type: Sim and Ground<br/>Contains: Task grading items<br/>Grading scale and Competency criteria"]

    TASK["TASK ITEMS<br/>---<br/>Take-off: SU / S / NS<br/>Approach: SU / S / NS<br/>CRM: 1 / 2 / 3 / 4 / 5"]

    CURR --> LESS --> FORM --> TASK

    style CURR fill:#e3f2fd,stroke:#2196f3,color:#000
    style LESS fill:#e3f2fd,stroke:#2196f3,color:#000
    style FORM fill:#c8e6c9,stroke:#4caf50,color:#000
    style TASK fill:#c8e6c9,stroke:#4caf50,color:#000
```

### Curriculum Entity — All Fields

| Field | Description |
|-------|-------------|
| ID | System-generated numeric identifier |
| Description | Full name of the curriculum (e.g., "A320 PBS Recurrent") |
| Abbreviation | Short code used for AIMS matching (e.g., "S FD IRPC") — **the key matching field** |
| Aircraft Type | Aircraft family this curriculum applies to (e.g., A320, A321, ATR) |
| Training Category | Category of training (e.g., Recurrent, Initial, Type Rating) |
| Regulatory Body | DGCA or other regulatory authority this curriculum satisfies |
| Validity Period | How long the certification remains valid after completion |
| Prerequisites | Other curricula or qualifications required before this can be taken |
| Status | Active or Inactive — inactive curricula are excluded from matching |
| Created Date | Date the record was created in TMS |
| Modified Date | Date the record was last updated |

### Lesson Entity — All Fields

| Field | Description |
|-------|-------------|
| ID | System-generated numeric identifier |
| Curriculum ID | Foreign key linking to the parent Curriculum |
| Abbreviation | Short name for the lesson (e.g., "A320 PBS") |
| Device Type | Equipment required (e.g., Full Flight Simulator, Fixed Base Simulator, Classroom) |
| Duration | Scheduled duration of the lesson (e.g., 04:00 hours) |
| AIMS Code | The code(s) from AIMS that should map to this lesson — **the key matching field** |
| Form | Short name of the grading form type |
| Form Template | The specific Grading Form Template assigned to this lesson |
| Sequence | Order of this lesson within the curriculum |
| Is Mandatory | Whether this lesson is mandatory for curriculum completion |
| Status | Active or Inactive |
| Created Date | Date the record was created |
| Modified Date | Date the record was last updated |

### Grading Form Template Entity — All Fields

| Field | Description |
|-------|-------------|
| Template Name | Unique name of the template (e.g., "PBS Form", "Skill Test Form") |
| Template Description | Numeric code used internally |
| Type | Training type this form applies to (e.g., Sim and Ground, Line) |
| Task Items | Individual grading criteria included in the form |
| Grading Scale | Scale used for each task (e.g., SU/S/NS, 1–5, Pass/Fail) |
| Competency Criteria | Minimum scores or criteria required to pass |
| Is Active | Whether the template is currently in use — **inactive templates cause RC-04** |
| Created Date | Date the template was created |
| Modified Date | Date the template was last updated |

---

## 6.5 The Automated Mapping Flow — How It Works Today

When TMS receives a training event from AIMS, it attempts to automatically generate a grading form through a three-step matching process. This process runs for every event in every refresh cycle.

```mermaid
flowchart TD
    START(["AIMS Event Received<br/>Curriculum: S FD IRPC 1<br/>Lesson: IOPC32"])

    S1["Step 1: Curriculum Match<br/>Search TMS Curricula<br/>where Abbreviation = AIMS Curriculum field"]
    S2["Step 2: Lesson Match<br/>Within matched Curriculum<br/>search for Lesson where AIMS Code = AIMS Lesson field"]
    S3["Step 3: Form Template Retrieval<br/>Read Form Template field<br/>from the matched Lesson<br/>Check if template is Active"]

    RC01(["MAPPING FAILURE<br/>RC-01: No curriculum found<br/>with matching Abbreviation"])
    RC02(["MAPPING FAILURE<br/>RC-02: No lesson found<br/>with matching AIMS Code"])
    RC03(["MAPPING FAILURE<br/>RC-03: Form template missing<br/>or inactive"])
    SUCCESS(["SUCCESS<br/>Grading form generated automatically<br/>Trainer can grade immediately"])

    START --> S1
    S1 -->|"Match found"| S2
    S1 -->|"No match"| RC01
    S2 -->|"Match found"| S3
    S2 -->|"No match"| RC02
    S3 -->|"Found and Active"| SUCCESS
    S3 -->|"Missing or Inactive"| RC03

    style START fill:#e3f2fd,stroke:#2196f3,color:#000
    style S1 fill:#f5f5f5,stroke:#9e9e9e,color:#000
    style S2 fill:#f5f5f5,stroke:#9e9e9e,color:#000
    style S3 fill:#f5f5f5,stroke:#9e9e9e,color:#000
    style RC01 fill:#ffcdd2,stroke:#f44336,color:#000
    style RC02 fill:#ffcdd2,stroke:#f44336,color:#000
    style RC03 fill:#ffcdd2,stroke:#f44336,color:#000
    style SUCCESS fill:#c8e6c9,stroke:#4caf50,color:#000
```

---

## 6.6 Where It Breaks — The Five Root Causes

The automated mapping process fails at predictable points. Each failure has been assigned a root cause code (RC-01 through RC-05) to allow precise tracking and resolution.

```mermaid
flowchart TD
    EVENT["AIMS Event Data<br/>Curriculum: S FD IRPC 1<br/>Lesson component: IOPC32<br/>Device: AIRBUS S56_86"]

    CURR_MATCH{"Curriculum Match<br/>Does Abbreviation match?"}
    LESS_MATCH{"Lesson Match<br/>Does AIMS Code match?"}
    FORM_CHECK{"Form Template<br/>Exists and Active?"}

    RC01["RC-01: Different Course Codes<br/>AIMS sends 'S FD IRPC 1'<br/>TMS has 'S FD IRPC'<br/>The '1' suffix causes mismatch"]
    RC02["RC-02: Missing Course Codes<br/>AIMS sends a curriculum code<br/>that does not exist in TMS at all"]
    RC03["RC-03: Lesson Component Mismatch<br/>AIMS sends 'IOPC32'<br/>TMS Lesson has 'OPC23'"]
    RC04["RC-04: Form Template Missing<br/>Lesson references a Form Template<br/>that has been deactivated<br/>or never configured"]
    RC05["RC-05: New AIMS Codes<br/>AIMS introduces a completely new code<br/>that TMS has never seen before"]

    SUCCESS["Grading Form Generated<br/>Training can proceed"]

    EVENT --> CURR_MATCH
    CURR_MATCH -->|"Match found"| LESS_MATCH
    CURR_MATCH -->|"Suffix mismatch"| RC01
    CURR_MATCH -->|"Code absent"| RC02
    CURR_MATCH -->|"Brand new code"| RC05
    LESS_MATCH -->|"Match found"| FORM_CHECK
    LESS_MATCH -->|"Component mismatch"| RC03
    FORM_CHECK -->|"Found and Active"| SUCCESS
    FORM_CHECK -->|"Missing or Inactive"| RC04

    style EVENT fill:#e3f2fd,stroke:#2196f3,color:#000
    style CURR_MATCH fill:#f5f5f5,stroke:#9e9e9e,color:#000
    style LESS_MATCH fill:#f5f5f5,stroke:#9e9e9e,color:#000
    style FORM_CHECK fill:#f5f5f5,stroke:#9e9e9e,color:#000
    style RC01 fill:#ffcdd2,stroke:#f44336,color:#000
    style RC02 fill:#ffcdd2,stroke:#f44336,color:#000
    style RC03 fill:#ffcdd2,stroke:#f44336,color:#000
    style RC04 fill:#ffcdd2,stroke:#f44336,color:#000
    style RC05 fill:#fff3e0,stroke:#ff9800,color:#000
    style SUCCESS fill:#c8e6c9,stroke:#4caf50,color:#000
```

---

## 6.7 The Existing Code Landscape

A core problem is that AIMS and TMS use different code identifiers for the same training events. The tables below show what trainers know (AIMS operational codes) against what TMS actually contains.

### SIM Codes

| What the Trainer Knows (AIMS Trainee Duty Code) | What TMS Has (Curriculum Abbreviation) | What TMS Has (Lesson AIMS Code) | Do They Match? |
|------------------------------------------------|----------------------------------------|--------------------------------|----------------|
| IRPC | S FD IRPC, S FD IRPC 1 | IOPC32, OPC23, IMFF32, Dual23, LPC320 | ❌ None of these are "IRPC" |
| HPBS | S FD hPBS | (various) | ⚠️ Close but not exact |
| PBS | S FD PBS | (various) | ⚠️ Partial match |
| CAT | (various) | (various) | ❌ Inconsistent |
| FF-7 | (various) | (various) | ❌ Inconsistent |

### LINE Codes

| What the Trainer Knows (AIMS Training Type) | What TMS Has | Match? |
|---------------------------------------------|--------------|--------|
| a, b, c, cca, d, e, f, g, h, k, l, m, o, p, q, r, s, t, u, v, w, x, y, z | Course codes like "L FO CUG 108" | ❌ Single-letter codes have no direct equivalent in TMS |

---

## 6.8 The Gap — Stated Precisely

The root cause of all the failures described in 6.6 is a single structural gap: there is no direct mapping between the codes that AIMS uses operationally and the Grading Form Templates that TMS uses to generate grading forms.

```mermaid
flowchart LR
    AIMS_CODE["AIMS Operational Codes<br/>---<br/>IRPC<br/>HPBS<br/>PBS<br/>a<br/>cca"]

    GAP["NO DIRECT LINK<br/>between these two"]

    TMS_FORM["TMS Grading Form Templates<br/>---<br/>Skill Test Form<br/>PBS Form<br/>Line Check Form<br/>OPC Form"]

    AIMS_CODE -. "NO DIRECT LINK<br/>between these two" .-> TMS_FORM

    style AIMS_CODE fill:#fff3e0,stroke:#ff9800,color:#000
    style TMS_FORM fill:#c8e6c9,stroke:#4caf50,color:#000
    style GAP fill:#ffcdd2,stroke:#f44336,color:#000
```

> **Gap Statement:** TMS has no way to go directly from an AIMS operational code (IRPC, HPBS, a, cca) to the correct Grading Form Template. The only path today is Curriculum → Lesson → Form Template, and that path breaks when AIMS codes do not match TMS Curriculum or Lesson codes.

This is not a data quality problem that can be solved by cleaning data once — it is a structural gap that causes recurring failures every time AIMS introduces a new code, changes a suffix, or when TMS configuration drifts from AIMS configuration.

---

## 6.9 The 30-Minute Refresh Cycle

AIMS pushes data to TMS in cycles of 30 minutes. This has important implications for how current the data in TMS is at any given point.

```mermaid
gantt
    title AIMS Refresh Cycles — 4-Hour Window
    dateFormat HH:mm
    axisFormat %H:%M

    section Refresh Cycles
    Cycle 1 refresh    :milestone, m1, 02:00, 0m
    Cycle 2 refresh    :milestone, m2, 02:30, 0m
    Cycle 3 refresh    :milestone, m3, 03:00, 0m
    Cycle 4 refresh    :milestone, m4, 03:30, 0m
    Cycle 5 refresh    :milestone, m5, 04:00, 0m
    Cycle 6 refresh    :milestone, m6, 04:30, 0m
    Cycle 7 refresh    :milestone, m7, 05:00, 0m
    Cycle 8 refresh    :milestone, m8, 05:30, 0m

    section SIM Session
    SIM Session Active :active, sim1, 02:30, 07:30

    section Stale Data Windows
    Stale window 1     :crit, stale1, 02:00, 02:30
    Stale window 2     :crit, stale2, 02:30, 03:00
    Stale window 3     :crit, stale3, 03:00, 03:30
    Stale window 4     :crit, stale4, 03:30, 04:00
    Stale window 5     :crit, stale5, 04:00, 04:30
    Stale window 6     :crit, stale6, 04:30, 05:00
    Stale window 7     :crit, stale7, 05:00, 05:30
```

| Fact | Implication |
|------|-------------|
| AIMS refreshes every 30 minutes | Between refreshes, TMS data could be up to 30 minutes old |
| 48 cycles per day | Each cycle brings the latest AIMS snapshot into TMS |
| Schedule changes happen in real-time in AIMS | A trainee could be added, removed, or swapped between two refresh cycles |
| TMS does not receive real-time change notifications | TMS only learns about changes when the next refresh cycle runs |

---

## 6.10 Current Workaround

When the automated mapping fails, there is no in-system way for a trainer to resolve the problem. The current workaround requires a multi-step manual process involving at least four handoffs and typically takes 24–48 hours to resolve.

```mermaid
flowchart TD
    FAIL(["Automated mapping fails<br/>Event stuck in Pending"])

    S1["Trainer discovers event<br/>cannot be graded<br/>(often hours later)"]
    S2["Trainer contacts Training Operations<br/>(phone call or email)"]
    S3["Training Ops reviews AIMS schedule<br/>identifies the correct form template"]
    S4["Training Ops raises IT ticket to AEPL<br/>(ServiceNow)"]
    S5["AEPL developer manually inserts<br/>or corrects the mapping<br/>in the production database"]
    SUCCESS(["Event can now be graded"])

    METRICS["Total elapsed time: 24–48 hours<br/>IT tickets raised: 15–20 per month<br/>Trainer time lost: approx 30 hours per month"]

    FAIL --> S1 --> S2 --> S3 --> S4 --> S5 --> SUCCESS
    S4 -.-> METRICS

    style FAIL fill:#ffcdd2,stroke:#f44336,color:#000
    style S1 fill:#f5f5f5,stroke:#9e9e9e,color:#000
    style S2 fill:#f5f5f5,stroke:#9e9e9e,color:#000
    style S3 fill:#f5f5f5,stroke:#9e9e9e,color:#000
    style S4 fill:#fff3e0,stroke:#ff9800,color:#000
    style S5 fill:#ffcdd2,stroke:#f44336,color:#000
    style SUCCESS fill:#c8e6c9,stroke:#4caf50,color:#000
    style METRICS fill:#fff3e0,stroke:#ff9800,color:#000
```

| Problem | Impact |
|---------|---------|
| Trainer cannot self-resolve | Dependent on Training Operations availability — delays start immediately |
| IT ticket required for every instance | 15–20 tickets per month for what should be a configuration task |
| Database-level fix by developer | Requires developer access to production database — risky, no UI audit trail |
| 24–48 hour resolution time | Grading delayed — potential DGCA compliance gap if grading window expires |
| No systemic fix | Same codes fail repeatedly, treated as one-off instead of being permanently mapped |

---

## 6.11 Section Summary

This section has established the complete baseline of the current system architecture. The table below summarises what has been documented.

| # | What Is Documented | Details |
|---|-------------------|---------|
| 1 | Two-system landscape | AIMS (scheduling) and TMS (training records) — their roles, ownership, and relationship |
| 2 | Two AIMS data feeds | SIM/Ground feed (12 fields) and LINE feed (16 fields) — both operational and pushing every 30 minutes |
| 3 | Key difference between feeds | SIM has no direct Aircraft Type field (inferred from Device); LINE provides it directly. SIM uses Trainee Duty Code; LINE uses Training Type |
| 4 | Three TMS core entities | Curriculum → Lesson → Grading Form Template hierarchy with all fields documented |
| 5 | Automated mapping flow | Three-step process: Curriculum match → Lesson match → Form Template retrieval |
| 6 | Five root causes of failure | RC-01 through RC-05, mapped to exact failure points in the automated flow |
| 7 | Code landscape analysis | AIMS codes vs. TMS codes — showing structural misalignment across SIM and LINE event types |
| 8 | The gap | No direct link between AIMS operational codes and TMS Form Templates — the structural root cause |
| 9 | 30-minute refresh constraint | Timing diagram showing data staleness windows and their operational implications |
| 10 | Current workaround | Manual process taking 24–48 hours involving four handoffs — 15–20 IT tickets and 30 trainer hours lost per month |

**Section 7 — Proposed Solution Architecture** will describe how the Manual Grading Fallback Module bridges the gap identified in Section 6.8, eliminating the need for IT intervention and enabling trainers to resolve mapping failures directly.

---

*End of Section 6*
