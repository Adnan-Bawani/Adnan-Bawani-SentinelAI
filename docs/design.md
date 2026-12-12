# UI/UX Design System & Typography Specifications

---

## 1. Design Philosophy
The visual identity is modeled after high-stakes **Cybersecurity Operations Centers (Cyber-SOC)** and military defense interfaces. The aesthetic combines a deep, non-fatiguing dark background (`#121212`) with high-contrast tactical accents, paired with classic, authoritative **Times New Roman** typography for an unmistakable sense of command, precision, and forensic rigor.

---

## 2. Color Palette & Token Definitions

| Token Name | Hex Code | Visual Swatch Preview | Intended Usage |
| :--- | :--- | :--- | :--- |
| **Primary Background** | `#121212` | `Dark Obsidian` | Full viewport background, root layout container. |
| **Card / Surface Background** | `#1C1C1C` | `Charcoal Slate` | Telemetry cards, modal dialogs, data table containers. |
| **Elevated Surface** | `#262626` | `Raised Gray` | Hover states, active tabs, dropdown menus. |
| **Border / Gridlines** | `#2E2E2E` | `Subtle Border` | Card outlines, table dividers, chart grid axes. |
| **Accent 1 (Safe / Active)** | `#00FF66` | `Neon Matrix Green` | Normal traffic stream, safe IP status, healthy KPI values, system active beacons. |
| **Accent 2 (Alert / Warning)** | `#FF9900` | `Amber Warning` | Medium-risk threats, pending user arbitration, cautionary telemetry spikes. |
| **Accent 3 (Danger / Blocked)** | `#FF3333` | `Critical Laser Red`| High-risk threats, autonomous firewall blocks, critical packet anomalies. |
| **Text Primary** | `#E0E0E0` | `Soft Off-White` | Primary headers, data metrics, table values, modal text. |
| **Text Muted / Secondary** | `#8E8E8E` | `Neutral Gray` | Subtitles, timestamps, unit labels, inactive icons. |

---

## 3. Typography System

The interface strictly adopts **Times New Roman** across headings, metrics, and content, giving the dashboard an authoritative forensic aesthetic.

### 3.1. Font Hierarchy
```css
font-family: 'Times New Roman', Times, serif;
color: #E0E0E0;
```

| Element | Size | Weight | Line Height | Letter Spacing | Color | Usage Example |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Display Title** | 30px | Bold (700) | 1.2 | Normal | `#E0E0E0` | Top Navigation Header, Main SOC Title |
| **H1 Section Header** | 22px | Bold (700) | 1.3 | Normal | `#E0E0E0` | "Live Traffic Visualizer", "Threat Queue" |
| **H2 Subheader** | 18px | Semi-Bold (600)| 1.4 | Normal | `#E0E0E0` | Card Titles, Modal Headers |
| **KPI Metric Value** | 26px | Bold (700) | 1.1 | +0.02em | `#00FF66` / `#FF9900` | "1,842 PPS", "99.8% Healthy" |
| **Body Regular** | 14px | Regular (400) | 1.6 | Normal | `#E0E0E0` | Alert descriptions, configuration forms |
| **Table Header** | 13px | Semi-Bold (600)| 1.4 | +0.04em | `#8E8E8E` | Column names: "Source IP", "Attack Type" |
| **Badge / Microcopy** | 11px | Bold (700) | 1.0 | +0.08em | High Contrast | "LOW RISK", "AUTO BLOCKED", "LIVE" |

---

## 4. UI Component Specifications

### 4.1. Risk Badges
- **Low Risk Tag:**
  - Background: `rgba(0, 255, 102, 0.12)`
  - Border: `1px solid #00FF66`
  - Text: `#00FF66` ("LOW RISK | 24%")
- **Medium Risk Tag:**
  - Background: `rgba(255, 153, 0, 0.12)`
  - Border: `1px solid #FF9900`
  - Text: `#FF9900` ("MED RISK | 68%")
- **High Risk Tag:**
  - Background: `rgba(255, 51, 51, 0.15)`
  - Border: `1px solid #FF3333`
  - Text: `#FF3333` ("HIGH RISK | AUTO BLOCKED")

### 4.2. Action Buttons
- **Safe / Primary Action (Start Traffic / Whitelist):**
  - Background: `#00FF66`, Text: `#121212` (Bold), Hover: `#00DD55` with green outer glow (`box-shadow: 0 0 12px rgba(0,255,102,0.4)`).
- **Warning Action (Investigate / Temporary Hold):**
  - Background: `#FF9900`, Text: `#121212` (Bold), Hover: `#E68A00` with amber outer glow.
- **Danger Action (Immediate Manual Block IP):**
  - Background: `#FF3333`, Text: `#FFFFFF` (Bold), Hover: `#D92626` with red outer glow.
- **Ghost / Neutral Action (Dismiss / Export):**
  - Background: `transparent`, Border: `1px solid #2E2E2E`, Text: `#E0E0E0`, Hover: Background `#262626`.

### 4.3. Real-Time Chart Specifications
- **Background:** `#1C1C1C` with border `#2E2E2E`.
- **Grid Lines:** `#252525` (dashed).
- **Line 1 (Benign Traffic):** Color `#00FF66`, line width 2px, filled gradient area under curve (`rgba(0, 255, 102, 0.15)`).
- **Line 2 (Attack Inbound):** Color `#FF3333`, line width 2px, filled gradient area under curve (`rgba(255, 51, 51, 0.25)`).

### 4.4. 15-Class Tactical Badges
To provide instant visual recognition across the 15 CIC-IDS2017 threat vectors, the interface applies high-contrast semantic badges:
- **`BENIGN`:** `bg-cyber-green/15 text-cyber-green border-cyber-green/40`
- **`DDoS` & `DoS Hulk`:** `bg-cyber-red/20 text-cyber-red border-cyber-red/50 shadow-neon-red`
- **`PortScan`:** `bg-cyber-amber/20 text-cyber-amber border-cyber-amber/40`
- **`Bot`:** `bg-cyber-cyan/20 text-cyber-cyan border-cyber-cyan/40`
- **`Infiltration`:** `bg-rose-950/60 text-rose-300 border-rose-500/50`
- **`Heartbleed`:** `bg-purple-950/60 text-purple-300 border-purple-500/50 shadow-neon-red`
- **`Web Attack - SQL Injection`:** `bg-red-950/60 text-red-300 border-red-500/50`
- **`Web Attack - XSS`:** `bg-orange-950/60 text-orange-300 border-orange-500/50`
- **`Web Attack - Brute Force` / `FTP-Patator` / `SSH-Patator`:** `bg-amber-950/60 text-amber-300 border-amber-500/50`
- **`DoS Slowloris` / `DoS SlowHTTPTest` / `DoS GoldenEye`:** `bg-yellow-950/60 text-yellow-300 border-yellow-500/50`

### 4.5. Modular Cyber-SOC Components
1. **`TrafficControls.jsx`:**
   - Multi-tier categorized select dropdown containing all 15 scenarios.
   - Target port indicator, source IP override, generation mode (`Dataset Replay` vs `Synthetic Signature`), asset criticality slider, and autonomous mitigation toggle.
2. **`MetricsOverview.jsx`:**
   - 4 Top-line KPI cards, Tri-Tier risk stratification continuous bar, and interactive 15-Class Detection Matrix with live counts, percentages, and severity tags.
3. **`AttackFeed.jsx`:**
   - Real-time streaming incident table with 15-class dynamic filter, risk tier filter, text search, and forensic inspector modal.

## 5. Tailwind CSS Drop-in Configuration

```javascript
// tailwind.config.js
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        cyber: {
          bg: "#121212",
          card: "#1C1C1C",
          elevated: "#262626",
          border: "#2E2E2E",
          safe: "#00FF66",
          warning: "#FF9900",
          danger: "#FF3333",
          text: "#E0E0E0",
          muted: "#8E8E8E",
        },
      },
      fontFamily: {
        times: ['"Times New Roman"', 'Times', 'serif'],
      },
      boxShadow: {
        'glow-safe': '0 0 15px rgba(0, 255, 102, 0.35)',
        'glow-warning': '0 0 15px rgba(255, 153, 0, 0.35)',
        'glow-danger': '0 0 15px rgba(255, 51, 51, 0.45)',
      },
    },
  },
  plugins: [],
};
```
