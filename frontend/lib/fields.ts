export type FieldDef = { key: string; label: string; kind: "text" | "number" | "list" };

export const FIELDS: Record<string, FieldDef[]> = {
  invoice: [
    { key: "invoice_number", label: "Invoice number", kind: "text" },
    { key: "invoice_date", label: "Date (YYYY-MM-DD)", kind: "text" },
    { key: "seller_name", label: "Seller", kind: "text" },
    { key: "seller_gstin", label: "Seller GSTIN", kind: "text" },
    { key: "buyer_name", label: "Buyer", kind: "text" },
    { key: "buyer_gstin", label: "Buyer GSTIN", kind: "text" },
    { key: "subtotal", label: "Subtotal", kind: "number" },
    { key: "cgst", label: "CGST", kind: "number" },
    { key: "sgst", label: "SGST", kind: "number" },
    { key: "igst", label: "IGST", kind: "number" },
    { key: "total_amount", label: "Total", kind: "number" },
  ],
  resume: [
    { key: "full_name", label: "Full name", kind: "text" },
    { key: "email", label: "Email", kind: "text" },
    { key: "phone", label: "Phone", kind: "text" },
    { key: "location", label: "Location", kind: "text" },
    { key: "current_title", label: "Current title", kind: "text" },
    { key: "current_company", label: "Current company", kind: "text" },
    { key: "total_experience_years", label: "Experience (years)", kind: "number" },
    { key: "skills", label: "Skills (comma separated)", kind: "list" },
  ],
};

// how a value is shown on screen
export function show(value: any, kind: FieldDef["kind"]) {
  if (value === null || value === undefined || value === "") return "-";
  if (kind === "list") return Array.isArray(value) ? value.join(", ") || "-" : value;
  return value;
}