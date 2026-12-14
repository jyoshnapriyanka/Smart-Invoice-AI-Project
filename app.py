
import streamlit as st
import pandas as pd
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from ai_extractor import extract_invoice_data
from validator import validate_invoice
from database import (
    save_invoice,
    get_invoice_history,
    find_duplicate_invoice
)


# -----------------------------
# Page Configuration
# -----------------------------

st.set_page_config(
    page_title="SmartInvoice AI",
    page_icon="S",
    layout="wide"
)

st.markdown("""
<style>
:root {
    --ink: #172033;
    --muted: #6b7280;
    --brand: #635bff;
    --brand-dark: #4d46d9;
    --surface: #ffffff;
    --line: #e8eaf1;
}

.stApp {
    background: #f5f7fb;
    color: var(--ink);
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #111827;
    border-right: 0;
}

[data-testid="stSidebar"] * {
    color: #f8fafc;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border-radius: 10px;
    padding: 10px 12px;
    margin: 3px 0;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: rgba(99, 91, 255, 0.28);
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 4px;
}

.block-container {
    max-width: 1180px;
    padding-top: 2.2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: var(--ink) !important;
    letter-spacing: -0.02em;
}

[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 8px 24px rgba(23, 32, 51, 0.05);
}

[data-testid="stMetricLabel"] {
    color: var(--muted);
}

[data-testid="stMetricValue"] {
    color: var(--ink);
}

[data-testid="stDataFrame"], [data-testid="stDataEditor"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 14px;
    overflow: hidden;
}

[data-testid="stTable"] table,
[data-testid="stTable"] th,
[data-testid="stTable"] td {
    border: 0 !important;
}

[data-testid="stTable"] table {
    border-collapse: collapse;
    width: 100%;
    background: #ffffff;
}

[data-testid="stTable"] th {
    background: #e9ebf5 !important;
    color: var(--ink) !important;
    padding: 12px 14px !important;
}

[data-testid="stTable"] td {
    background: #ffffff;
    color: var(--ink);
    padding: 12px 14px !important;
}

.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
    border-radius: 10px;
    border: 1px solid var(--line);
    min-height: 44px;
    font-weight: 600;
}

.stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] > button[kind="primary"] {
    background: var(--brand);
    border-color: var(--brand);
}

.stButton > button[kind="primary"]:hover, [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
    background: var(--brand-dark);
    border-color: var(--brand-dark);
}

[data-testid="stFileUploader"] {
    background: var(--surface);
    border: 2px dashed #aaaef2;
    border-radius: 16px;
    padding: 18px;
}

[data-testid="stFileUploaderDropzone"] {
    background: #f8f8ff;
    border: 0;
    border-radius: 12px;
    min-height: 150px;
    align-items: center;
}

[data-testid="stFileUploaderDropzoneInstructions"] {
    color: var(--ink);
}

[data-testid="stFileUploaderDropzone"] button {
    background: var(--brand) !important;
    color: #ffffff !important;
    border: 2px solid var(--brand) !important;
    border-radius: 9px !important;
    min-height: 44px;
    padding: 8px 18px;
    font-weight: 700;
    box-shadow: 0 6px 16px rgba(99, 91, 255, 0.22);
}

[data-testid="stFileUploaderDropzone"] button:hover {
    background: var(--brand-dark) !important;
    border-color: var(--brand-dark) !important;
}

[data-testid="stDownloadButton"] > button {
    background: #111827;
    color: #ffffff;
    border: 2px solid #111827;
    font-weight: 700;
    box-shadow: 0 6px 16px rgba(17, 24, 39, 0.14);
}

[data-testid="stDownloadButton"] > button:hover {
    background: #263249;
    border-color: #263249;
}

.hero {
    background: linear-gradient(135deg, #171d31 0%, #30396a 58%, #635bff 100%);
    border-radius: 20px;
    padding: 32px 36px;
    margin-bottom: 24px;
    color: white;
    box-shadow: 0 16px 40px rgba(35, 42, 74, 0.16);
}

.hero h1 {
    color: white !important;
    margin: 0 0 8px 0;
}

.hero p {
    color: #dfe3f4;
    margin: 0;
    font-size: 1.05rem;
}

.section-card {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 20px;
}

.duplicate-warning {
    background: #fff4c2;
    border: 1px solid #e2b33b;
    border-left: 5px solid #d99a00;
    border-radius: 10px;
    color: #5f4500;
    margin: 8px 0 16px;
    padding: 14px 16px;
}

div[data-testid="stTextInput"] input,
div[data-testid="stSelectbox"] > div {
    border-radius: 9px;
}
</style>
""", unsafe_allow_html=True)


# -----------------------------
# Session State
# -----------------------------

if "extracted_invoice" not in st.session_state:
    st.session_state.extracted_invoice = None

if "saved_message" not in st.session_state:
    st.session_state.saved_message = False


# -----------------------------
# Sidebar
# -----------------------------

st.sidebar.title("🧾 SmartInvoice AI")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Upload & Extract",
        "Invoice History"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "AI-powered extraction & document management"
)

TAX_RATE = Decimal("0.18")
CENT = Decimal("0.01")


def parse_decimal(value):
    if value is None or pd.isna(value) or str(value).strip() == "":
        return None

    try:
        amount = Decimal(str(value).replace(",", "").strip())
    except InvalidOperation:
        return None

    return amount if amount.is_finite() else None


def calculate_invoice_totals(line_items):
    item_amounts = []

    for item in line_items:
        if not str(item.get("description") or "").strip():
            continue

        amount = parse_decimal(item.get("amount"))

        if amount is None:
            quantity = parse_decimal(item.get("quantity"))
            unit_price = parse_decimal(item.get("unit_price"))

            if quantity is None or unit_price is None:
                return None

            amount = quantity * unit_price

        item_amounts.append(amount)

    if not item_amounts:
        return None

    subtotal = sum(item_amounts, Decimal("0"))
    tax_amount = sum(
        (
            amount * TAX_RATE
        ).quantize(CENT, rounding=ROUND_HALF_UP)
        for amount in item_amounts
    )

    return subtotal, tax_amount, subtotal + tax_amount


def build_invoice_history_export(history):
    export_rows = []

    for row in history:
        try:
            invoice_data = json.loads(row["invoice_data"] or "{}")
        except json.JSONDecodeError:
            invoice_data = {}

        line_items = invoice_data.get("line_items") or []

        if not line_items:
            export_rows.append({
                "ID": row["id"],
                "Vendor": row["vendor_name"],
                "Invoice Number": row["invoice_number"],
                "Invoice Date": row["invoice_date"],
                "Due Date": invoice_data.get("due_date"),
                "Currency": row["currency"],
                "Subtotal": invoice_data.get("subtotal"),
                "Tax Amount": invoice_data.get("tax_amount"),
                "Total Amount": row["total_amount"],
                "Payment Status": row["payment_status"],
                "Validation Status": row["validation_status"],
                "Created At": row["created_at"],
                "Line Item Description": None,
                "Quantity": None,
                "Unit Price": None,
                "Line Item Amount": None
            })
            continue

        for item in line_items:
            export_rows.append({
                "ID": row["id"],
                "Vendor": row["vendor_name"],
                "Invoice Number": row["invoice_number"],
                "Invoice Date": row["invoice_date"],
                "Due Date": invoice_data.get("due_date"),
                "Currency": row["currency"],
                "Subtotal": invoice_data.get("subtotal"),
                "Tax Amount": invoice_data.get("tax_amount"),
                "Total Amount": row["total_amount"],
                "Payment Status": row["payment_status"],
                "Validation Status": row["validation_status"],
                "Created At": row["created_at"],
                "Line Item Description": item.get("description"),
                "Quantity": item.get("quantity"),
                "Unit Price": item.get("unit_price"),
                "Line Item Amount": item.get("amount")
            })

    return pd.DataFrame(export_rows)


# -----------------------------
# Dashboard
# -----------------------------

if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <h1>SmartInvoice AI Dashboard</h1>
        <p>Turn invoice documents into verified, searchable records.</p>
    </div>
    """, unsafe_allow_html=True)

    history = get_invoice_history()

    total_invoices = len(history)

    total_value = sum(
        float(row["total_amount"] or 0)
        for row in history
    )

    needs_review = sum(
        1 for row in history
        if row["validation_status"] != "Valid"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Invoices",
        total_invoices
    )

    col2.metric(
        "Total Invoice Value",
        f"{total_value:,.2f}"
    )

    col3.metric(
        "Needs Review",
        needs_review
    )

    st.divider()

    st.subheader("Recent Invoices")

    if history:

        recent_data = []

        for row in history[:10]:

            recent_data.append({
                "ID": row["id"],
                "Vendor": row["vendor_name"],
                "Invoice Number": row["invoice_number"],
                "Date": row["invoice_date"],
                "Amount": row["total_amount"],
                "Currency": row["currency"],
                "Status": row["validation_status"]
            })

        st.dataframe(
            pd.DataFrame(recent_data),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No invoices saved yet. "
            "Upload your first invoice to get started."
        )


# -----------------------------
# Upload & Extract
# -----------------------------

elif page == "Upload & Extract":

    st.markdown("""
    <div class="hero">
        <h1>Upload & Extract Invoice</h1>
        <p>Upload an image or PDF and let AI prepare the invoice for review.</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Choose invoice document (PDF or image)",
        type=["png", "jpg", "jpeg", "webp", "pdf"]
    )

    if uploaded_file:

        st.markdown("""
        <style>
        [data-testid="stFileUploaderDropzone"] button {
            display: none !important;
        }
        </style>
        """, unsafe_allow_html=True)

        st.info(
            f"Uploaded file: {uploaded_file.name}"
        )

        if uploaded_file.type.startswith("image/"):

            st.image(
                uploaded_file,
                caption="Uploaded Invoice",
                use_container_width=True
            )

        if st.button(
            "🤖 Extract Invoice Details",
            type="primary"
        ):

            try:

                with st.spinner(
                    "Gemini AI is analyzing your invoice..."
                ):

                    file_bytes = uploaded_file.getvalue()

                    mime_type = uploaded_file.type

                    extracted_data = extract_invoice_data(
                        file_bytes,
                        mime_type
                    )

                    st.session_state.extracted_invoice = (
                        extracted_data
                    )

                    st.session_state.saved_message = False

                st.success(
                    "Invoice extraction successful!"
                )

            except Exception as error:

                st.error(
                    f"Extraction failed: {error}"
                )


    # -----------------------------
    # Invoice Review and Editing
    # -----------------------------

    if st.session_state.extracted_invoice:

        data = st.session_state.extracted_invoice

        st.divider()

        st.subheader("Line Items")

        original_items = data.get("line_items") or []

        if original_items:
            items_df = pd.DataFrame(original_items).reindex(columns=[
                "description",
                "quantity",
                "unit_price",
                "amount"
            ])
            items_table = items_df.rename(columns={
                "description": "Description",
                "quantity": "Quantity",
                "unit_price": "Unit Price",
                "amount": "Amount"
            })
        else:
            items_df = pd.DataFrame(
                columns=[
                    "description",
                    "quantity",
                    "unit_price",
                    "amount"
                ]
            )
            items_table = pd.DataFrame([{
                "Description": "No line items detected",
                "Quantity": "—",
                "Unit Price": "—",
                "Amount": "—"
            }])

        st.table(items_table.reset_index(drop=True))

        line_items_data = items_df.to_dict(orient="records")
        invoice_totals = calculate_invoice_totals(
            line_items_data
        )

        tax_col, total_col = st.columns(2)
        if invoice_totals is None:
            tax_col.metric("Tax Amount", "—")
            total_col.metric("Total Bill", "—")
            st.warning(
                "18% tax cannot be calculated until product line items "
                "with valid amounts are available."
            )
        else:
            subtotal, tax_amount, total_amount = invoice_totals
            tax_col.metric("Tax Amount", f"{tax_amount:,.2f}")
            total_col.metric("Total Bill", f"{total_amount:,.2f}")

        save_button = st.button(
            "💾 Validate & Save Invoice",
            type="primary"
        )


        # -----------------------------
        # Save Invoice
        # -----------------------------

        if save_button:

            if invoice_totals is None:
                st.error(
                    "Cannot save this invoice until product line items "
                    "with valid amounts are available."
                )
                st.stop()

            subtotal, tax_amount, total_amount = invoice_totals

            updated_items = items_df.fillna("").to_dict(
                orient="records"
            )

            updated_items = [
                item for item in updated_items
                if str(item.get("description", "")).strip()
            ]

            updated_data = {
                "vendor_name": data.get("vendor_name"),
                "invoice_number": data.get("invoice_number"),
                "invoice_date": data.get("invoice_date"),
                "due_date": data.get("due_date"),
                "currency": data.get("currency"),
                "subtotal": float(subtotal),
                "tax_amount": float(tax_amount),
                "total_amount": float(total_amount),
                "payment_status": data.get("payment_status"),
                "line_items": updated_items
            }

            # -----------------------------
            # Invoice Validation
            # -----------------------------

            validation_result = validate_invoice(
                updated_data
            )

            st.subheader("🔍 Validation Results")

            status = validation_result["status"]

            if status == "Valid":

                st.success(
                    "Invoice passed validation checks."
                )

            elif status == "Warnings Found":

                st.warning(
                    "Invoice has warnings. Please review."
                )

            else:

                st.error(
                    "Required invoice information is missing."
                )

            for error in validation_result["errors"]:

                st.error(error)

            for warning in validation_result["warnings"]:

                st.warning(warning)


            # -----------------------------
            # Duplicate Invoice Detection
            # -----------------------------

            duplicate = find_duplicate_invoice(
                updated_data["vendor_name"],
                updated_data["invoice_number"]
            )

            if duplicate:

                st.error(
                    "⚠️ Duplicate Invoice Detected!"
                )

                st.markdown(
                    '<div class="duplicate-warning">'
                    '<strong>This invoice already exists in the database.</strong> '
                    'It will not be saved again.'
                    '</div>',
                    unsafe_allow_html=True
                )

                st.write(
                    "**Existing Invoice ID:**",
                    duplicate["id"]
                )

                st.write(
                    "**Vendor:**",
                    duplicate["vendor_name"]
                )

                st.write(
                    "**Invoice Number:**",
                    duplicate["invoice_number"]
                )

                st.write(
                    "**Existing Amount:**",
                    duplicate["total_amount"]
                )

                st.write(
                    "**Previously Saved At:**",
                    duplicate["created_at"]
                )

            else:

                # -----------------------------
                # Save New Invoice
                # -----------------------------

                invoice_id = save_invoice(
                    updated_data,
                    validation_status=status
                )

                st.success(
                    f"Invoice saved successfully! "
                    f"Invoice ID: {invoice_id}"
                )

                st.session_state.extracted_invoice = None

                st.session_state.saved_message = True

                st.rerun()


# -----------------------------
# Invoice History
# -----------------------------

elif page == "Invoice History":

    st.markdown("""
    <div class="hero">
        <h1>Invoice History</h1>
        <p>Browse saved invoices and export your records.</p>
    </div>
    """, unsafe_allow_html=True)

    history = get_invoice_history()

    if history:

        history_data = []

        for row in history:

            history_data.append({
                "ID": row["id"],
                "Vendor": row["vendor_name"],
                "Invoice Number": row["invoice_number"],
                "Invoice Date": row["invoice_date"],
                "Amount": row["total_amount"],
                "Currency": row["currency"],
                "Payment Status": row["payment_status"],
                "Validation Status": row["validation_status"],
                "Created At": row["created_at"]
            })

        df = pd.DataFrame(history_data)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("📥 Export Invoice History")

        export_df = build_invoice_history_export(history)

        csv_data = export_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="⬇️ Download Invoice History CSV",
            data=csv_data,
            file_name="smartinvoice_history.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No invoices available. "
            "Upload and save an invoice first."
        )
