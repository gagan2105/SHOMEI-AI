export interface EvidenceNodeData {
  id: string
  label: string
  shortLabel: string
  category: "document" | "ledger" | "firewall" | "agent" | "chain"
  status: "verified" | "partial" | "contradiction" | "pending"
  amount?: string
  hash: string
  confidence: number
  summary: string
  sourceRef: string
  position: [number, number, number]
}

export interface EvidenceEdgeData {
  from: string
  to: string
  relation: "matches" | "conflicts" | "analyzes" | "anchors"
  label: string
}

export const EVIDENCE_NODES: EvidenceNodeData[] = [
  {
    id: "po-1042",
    label: "Purchase Order PO-1042",
    shortLabel: "PO-1042",
    category: "document",
    status: "verified",
    amount: "₹4,80,000.00",
    hash: "8f4e2a91c0d4...b319",
    confidence: 0.98,
    summary: "Authorized procurement order for 120 industrial valve units @ ₹4,000/unit.",
    sourceRef: "PO-1042.pdf · Page 1",
    position: [-2.8, 1.1, 0.4],
  },
  {
    id: "inv-2048",
    label: "Vendor Invoice INV-2048",
    shortLabel: "INV-2048",
    category: "document",
    status: "contradiction",
    amount: "₹5,08,800.00",
    hash: "3c1b7d42e9a1...f72a",
    confidence: 0.94,
    summary: "Billed ₹28,800 above PO baseline (126 units / GST line discrepancy flagged).",
    sourceRef: "INV-2048.pdf · Page 1–2",
    position: [-1.1, 1.85, -0.7],
  },
  {
    id: "grn-887",
    label: "Goods Receipt GRN-887",
    shortLabel: "GRN-887",
    category: "document",
    status: "verified",
    amount: "120 units",
    hash: "a912f0c38b55...6e40",
    confidence: 0.96,
    summary: "Warehouse dock confirmed physical receipt of 120 units with zero damaged crates.",
    sourceRef: "GRN-887.pdf · Dock Log",
    position: [-2.2, -1.25, -0.5],
  },
  {
    id: "bank-771",
    label: "Bank Settlement TXN-771",
    shortLabel: "BANK-771",
    category: "ledger",
    status: "partial",
    amount: "₹4,80,000.00",
    hash: "d054e9a21f18...c801",
    confidence: 0.99,
    summary: "Partial NEFT settlement cleared matching PO-1042. Balance ₹28,800 held pending review.",
    sourceRef: "HDFC-Stmt-Dec.csv · Row 42",
    position: [-0.3, -1.65, 0.9],
  },
  {
    id: "gst-2b",
    label: "GST Record GSTR-2B",
    shortLabel: "GST-2B",
    category: "ledger",
    status: "verified",
    amount: "₹86,400 tax",
    hash: "55ab1c0f99d7...229e",
    confidence: 0.95,
    summary: "Supplier tax filing reflects ₹4,80,000 taxable base (18% GST = ₹86,400).",
    sourceRef: "GSTR2B-2026-12.json",
    position: [0.4, 0.35, 1.8],
  },
  {
    id: "firewall-1",
    label: "Contradiction Firewall #CF-09",
    shortLabel: "FIREWALL",
    category: "firewall",
    status: "contradiction",
    amount: "Δ ₹28,800.00",
    hash: "e7c2b0104a8f...9a33",
    confidence: 1.0,
    summary: "Original INV-2048 & PO-1042 claims preserved immutably — discrepancy cannot be hidden.",
    sourceRef: "Firewall Snapshot #CF-09",
    position: [0.9, 1.0, -0.6],
  },
  {
    id: "agent-inv",
    label: "Active Investigation Agent",
    shortLabel: "LANGGRAPH",
    category: "agent",
    status: "pending",
    hash: "11de93f62c04...4d55",
    confidence: 0.87,
    summary: "Evaluated 3 competing hypotheses; primary hypothesis: duplicate freight / 6-unit overbill.",
    sourceRef: "Agent Execution · Case #409",
    position: [2.1, -0.5, -0.2],
  },
  {
    id: "chain-proof",
    label: "SHOMEIAuditRegistry Proof",
    shortLabel: "ON-CHAIN",
    category: "chain",
    status: "verified",
    hash: "0x9b4f...38e2d1",
    confidence: 1.0,
    summary: "SHA-256 hashes anchored on EVM. Proves file integrity only — independent of AI truth claims.",
    sourceRef: "Chain ID 31337 · Block #14,209",
    position: [2.9, 1.25, 0.65],
  },
]

export const EVIDENCE_EDGES: EvidenceEdgeData[] = [
  { from: "po-1042", to: "inv-2048", relation: "conflicts", label: "Amount +₹28,800" },
  { from: "po-1042", to: "grn-887", relation: "matches", label: "120 units exact" },
  { from: "grn-887", to: "bank-771", relation: "matches", label: "Settlement basis" },
  { from: "inv-2048", to: "firewall-1", relation: "conflicts", label: "Claim preserved" },
  { from: "po-1042", to: "firewall-1", relation: "matches", label: "Baseline preserved" },
  { from: "gst-2b", to: "bank-771", relation: "matches", label: "Tax base aligns" },
  { from: "gst-2b", to: "firewall-1", relation: "analyzes", label: "Supports PO value" },
  { from: "firewall-1", to: "agent-inv", relation: "analyzes", label: "Investigation trigger" },
  { from: "bank-771", to: "agent-inv", relation: "analyzes", label: "Payment evidence" },
  { from: "firewall-1", to: "chain-proof", relation: "anchors", label: "Hash anchored" },
  { from: "agent-inv", to: "chain-proof", relation: "anchors", label: "Passport snapshot" },
]

export const SAMPLE_DOCUMENTS = [
  {
    id: "DOC-4091",
    name: "INV-2048_KurodaPrecision.pdf",
    type: "Invoice",
    vendor: "Kuroda Precision Pvt Ltd",
    amount: "₹5,08,800.00",
    date: "2026-12-11",
    status: "contradiction" as const,
    confidence: 94.2,
    sha256: "3c1b7d42e9a1f88b76d44e11f20c3a6d99a01b22c4f8e71a99310f12b7c4f72a",
  },
  {
    id: "DOC-4090",
    name: "PO-1042_Authorized.pdf",
    type: "Purchase Order",
    vendor: "Kuroda Precision Pvt Ltd",
    amount: "₹4,80,000.00",
    date: "2026-12-03",
    status: "verified" as const,
    confidence: 98.4,
    sha256: "8f4e2a91c0d45a781b39e0cc2281fd449a77e013c6b5a98d2f4419ea0b62b319",
  },
  {
    id: "DOC-4089",
    name: "GRN-887_DockLog.png",
    type: "Goods Receipt",
    vendor: "Kuroda Precision Pvt Ltd",
    amount: "120 units",
    date: "2026-12-09",
    status: "verified" as const,
    confidence: 96.1,
    sha256: "a912f0c38b55d102a74c8e99b103f7a56e809d124c3b7a6f82019d3ce4126e40",
  },
  {
    id: "DOC-4088",
    name: "HDFC_Statement_Dec2026.csv",
    type: "Bank Statement",
    vendor: "HDFC Bank Corporate",
    amount: "₹4,80,000.00",
    date: "2026-12-12",
    status: "partial" as const,
    confidence: 99.3,
    sha256: "d054e9a21f1844bb091ac77e23d51a60c9821f45e603ab7c148f9a2d55e1c801",
  },
  {
    id: "DOC-4087",
    name: "INV-2031_ZenithLogistics.pdf",
    type: "Invoice",
    vendor: "Zenith Logistics LLP",
    amount: "₹1,42,500.00",
    date: "2026-12-08",
    status: "verified" as const,
    confidence: 97.6,
    sha256: "7b2109ae4c33d811f02a6e44c9910b72da348e1102fc9a775b3e1190da62e104",
  },
]

export const AGENT_PIPELINE = [
  { name: "Intake / Triage", role: "Dedup & Routing", status: "complete" as const, latency: "120ms" },
  { name: "Understanding", role: "OCR + SLM Fields", status: "complete" as const, latency: "640ms" },
  { name: "Entity Resolution", role: "Vendor & GSTIN", status: "complete" as const, latency: "210ms" },
  { name: "Recon Planner", role: "Rules & Tolerances", status: "complete" as const, latency: "180ms" },
  { name: "Contradiction Sentinel", role: "Firewall Snapshot", status: "flagged" as const, latency: "290ms" },
  { name: "Active Investigation", role: "Hypotheses & Draft", status: "active" as const, latency: "1.4s" },
  { name: "Review Coordinator", role: "Human Approval Gate", status: "awaiting" as const, latency: "Paused" },
]

export const HYPOTHESES = [
  {
    id: "H-1",
    title: "6-Unit Overbilling on Invoice INV-2048",
    probability: 68,
    status: "primary" as const,
    supporting: ["GRN-887 logged 120 units received", "GSTR-2B taxable base aligns with ₹4,80,000"],
    opposing: ["Vendor PDF references supplementary crate #6 without signed annexure"],
    nextAction: "Request signed delivery challan or credit note for ₹28,800 from Kuroda Precision.",
  },
  {
    id: "H-2",
    title: "Unrecorded Expedited Freight Surcharge",
    probability: 22,
    status: "competing" as const,
    supporting: ["Shipment arrived 2 days ahead of PO schedule"],
    opposing: ["PO-1042 states DDP pricing with freight included"],
    nextAction: "Check courier manifest and buyer email approval thread.",
  },
  {
    id: "H-3",
    title: "Duplicate Tax Line Extraction Artifact",
    probability: 10,
    status: "competing" as const,
    supporting: ["Subtotal + 18% GST sits near rounded discrepancy range"],
    opposing: ["Bounding box confidence on total field is 94.2%"],
    nextAction: "Verify page-2 summary line manually in Document Viewer.",
  },
]

export const RECON_ROWS = [
  {
    id: "CASE-409",
    vendor: "Kuroda Precision Pvt Ltd",
    poAmount: 480000,
    invoiceAmount: 508800,
    grnQty: "120 / 120",
    bankPaid: 480000,
    gstTaxable: 480000,
  },
  {
    id: "CASE-408",
    vendor: "Zenith Logistics LLP",
    poAmount: 142500,
    invoiceAmount: 142500,
    grnQty: "1 / 1",
    bankPaid: 142500,
    gstTaxable: 142500,
  },
  {
    id: "CASE-407",
    vendor: "Meridian Steel Co",
    poAmount: 820000,
    invoiceAmount: 824100,
    grnQty: "40 / 40",
    bankPaid: 820000,
    gstTaxable: 820000,
  },
  {
    id: "CASE-406",
    vendor: "Astra Packaging Works",
    poAmount: 215000,
    invoiceAmount: 214950,
    grnQty: "500 / 500",
    bankPaid: 214950,
    gstTaxable: 215000,
  },
]

export const SLM_BENCHMARKS = [
  {
    name: "Deterministic Regex Fallback",
    tag: "Rule Engine",
    fieldAccuracy: 64,
    jsonValidity: 100,
    latencyMs: 12,
    sizeLabel: "< 1 MB",
    tone: "slate" as const,
  },
  {
    name: "Gemini 1.5 Pro (API)",
    tag: "Cloud Teacher",
    fieldAccuracy: 94,
    jsonValidity: 98,
    latencyMs: 1480,
    sizeLabel: "API",
    tone: "violet" as const,
  },
  {
    name: "Phi-3 Mini + LoRA (Target)",
    tag: "Domain SLM",
    fieldAccuracy: 91,
    jsonValidity: 99,
    latencyMs: 185,
    sizeLabel: "~2.3 GB (4-bit)",
    tone: "emerald" as const,
  },
]
