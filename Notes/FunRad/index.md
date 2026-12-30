---
title: FunRad — Fun Radar Project
---

Design notes, simulations and measurements for FunRad. The list below follows the vault's folder structure and includes every page.

## Interactive reports

- [Radar performance — leakage and PLL phase noise](Reports/Radar%20performance.md)

## Pages

- [[FunRad Rev.A Specification]]
- [[Implementation Readiness Suggestions]]
- [[Simulation Closure Checklist]]
- **Frontend/**
  - [[Frontend/Frontend Description|Frontend Description]]
  - [[Frontend/RF Architecture|RF Architecture]]
  - [[Frontend/RF Calculations|RF Calculations]]
  - [[Frontend/Wilkinson Divider Options|Wilkinson Divider Options]]
  - [[Frontend/Power Detector Matching|Power Detector Matching]]
  - [[Frontend/LNA Matching|LNA Matching]]
  - [[Frontend/Saw Generator Design|Saw Generator Design]]
  - [[Frontend/FunRad Stages Calculations.ods|Calculation workbook]]
  - **Coupler/**
    - [[Frontend/Coupler/TX Coupler EM Method|TX Coupler EM Method]]
    - [[Frontend/Coupler/Quasi-static 2-D Solver|Quasi-static 2-D Solver]]
    - [[Frontend/Coupler/Coupler Simulation Catalogue|Coupler Simulation Catalogue]]
    - [[Frontend/Coupler/Coupler Connector De-embedding|Coupler — measured directivity and connector de-embedding]]
    - [[Frontend/Coupler/Half-wave Coupler Design|Half-wave coupler — new FR-4 design]]
    - [[Frontend/Coupler/OpenEMS Coupler Cross-check|OpenEMS — independent solver check]]
  - **Coupon/**
    - [[Frontend/Coupon/index|PCB coupon overview]]
    - [[Frontend/Coupon/01_PCB_ONLY_RESULTS|01 — PCB-only model]]
    - [[Frontend/Coupon/02_MODAL_PORT_CHECK|02 — PCB modal-port control]]
    - [[Frontend/Coupon/03_CONNECTOR_GEOMETRY|03 — Simplified connector geometry]]
    - [[Frontend/Coupon/04_COAX_RESULTS|04 — Connector-inclusive control]]
    - [[Frontend/Coupon/05_L2_CUTOUT_RESULTS|05 — Initial L2 cutouts]]
    - [[Frontend/Coupon/06_L2_CUTOUT_FLATNESS_SWEEP|06 — Cutout geometry search]]
    - [[Frontend/Coupon/07_BROADBAND_CHECK|07 — Broadband verification]]
    - [[Frontend/Coupon/08_MESH_REFINEMENT|08 — Mesh refinement]]
    - [[Frontend/Coupon/09_L3_CUTOUT_RESULTS|09 — L3 cutout experiment]]
    - [[Frontend/Coupon/10_DIELECTRIC_SENSITIVITY|10 — Dielectric sensitivity]]
    - [[Frontend/Coupon/11_REVB_MEASUREMENT_COMPARISON|11 — Revision B: simulation versus measurement]]
    - [[Frontend/Coupon/12_LINE_PARAMETERS_AND_MASK|12 — Line parameters and solder mask]]
    - [[Frontend/Coupon/13_LAUNCH_S_PARAMETERS|13 — Launch S-parameters: measured versus EMerge]]
- **Antenna/**
  - [[Antenna/Antenna Rev.A|Antenna Rev.A]]
  - [[Antenna/Antenna Rev.A S11 parameters|Antenna Rev.A S11 parameters]]
  - [[Antenna/Antenna Rev.A Directivity|Antenna Rev.A Directivity]]
- **Generated/**
  - [[Generated/FunRad Rev.A Results|FunRad Rev.A Results]]
- **Excalidraw/**
  - [[Excalidraw/FunRadBlockDiagram.excalidraw|FunRad block diagram]]
  - [[Excalidraw/TxPathWithDAC.excalidraw|TX path with DAC]]
  - [[Excalidraw/TxPathWithPLL.excalidraw|TX path with PLL]]

## Assets

- `images/` — shared plots and illustrations.
- `Claude outputs/` — supporting drawings and screenshots.
