# =========================================================
# SMARTINVOICE AI - INVOICE VALIDATOR
# =========================================================

def validate_invoice(data):

    errors = []
    warnings = []

    # -----------------------------------------------------
    # 1. REQUIRED FIELD VALIDATION
    # -----------------------------------------------------

    required_fields = [
        "vendor_name",
        "invoice_number",
        "invoice_date",
        "total_amount"
    ]

    for field in required_fields:

        value = data.get(field)

        if value is None or str(value).strip() == "":
            errors.append(f"Missing required field: {field}")

    # -----------------------------------------------------
    # 2. NUMERIC VALIDATION
    # -----------------------------------------------------

    try:
        subtotal = float(data.get("subtotal") or 0)
    except (ValueError, TypeError):
        subtotal = 0
        errors.append("Invalid subtotal value")

    try:
        tax_amount = float(data.get("tax_amount") or 0)
    except (ValueError, TypeError):
        tax_amount = 0
        errors.append("Invalid tax amount")

    try:
        total_amount = float(data.get("total_amount") or 0)
    except (ValueError, TypeError):
        total_amount = 0
        errors.append("Invalid total amount")

    # -----------------------------------------------------
    # 3. NEGATIVE AMOUNT CHECK
    # -----------------------------------------------------

    if subtotal < 0:
        errors.append("Subtotal cannot be negative")

    if tax_amount < 0:
        errors.append("Tax amount cannot be negative")

    if total_amount < 0:
        errors.append("Total amount cannot be negative")

    # -----------------------------------------------------
    # 4. LINE ITEM VALIDATION
    # -----------------------------------------------------

    line_items = data.get("line_items", [])

    calculated_subtotal = 0

    for index, item in enumerate(line_items, start=1):

        try:
            quantity = float(item.get("quantity") or 0)
            unit_price = float(item.get("unit_price") or 0)
            item_amount = float(item.get("amount") or 0)

        except (ValueError, TypeError):
            errors.append(
                f"Invalid numeric value in line item {index}"
            )
            continue

        # Negative values
        if quantity < 0:
            errors.append(
                f"Negative quantity in line item {index}"
            )

        if unit_price < 0:
            errors.append(
                f"Negative unit price in line item {index}"
            )

        if item_amount < 0:
            errors.append(
                f"Negative amount in line item {index}"
            )

        # Quantity × Unit Price Check
        expected_amount = quantity * unit_price

        if abs(expected_amount - item_amount) > 1:
            warnings.append(
                f"Line item {index} amount mismatch: "
                f"Expected {expected_amount:.2f}, "
                f"Found {item_amount:.2f}"
            )

        calculated_subtotal += item_amount

    # -----------------------------------------------------
    # 5. SUBTOTAL VALIDATION
    # -----------------------------------------------------

    if line_items:

        if abs(calculated_subtotal - subtotal) > 1:

            warnings.append(
                f"Subtotal mismatch: "
                f"Line items total {calculated_subtotal:.2f}, "
                f"Invoice subtotal {subtotal:.2f}"
            )

    # -----------------------------------------------------
    # 6. TOTAL AMOUNT VALIDATION
    # -----------------------------------------------------

    expected_total = subtotal + tax_amount

    if abs(expected_total - total_amount) > 1:

        warnings.append(
            f"Total amount mismatch: "
            f"Expected {expected_total:.2f}, "
            f"Found {total_amount:.2f}"
        )

    # -----------------------------------------------------
    # 7. FINAL VALIDATION STATUS
    # -----------------------------------------------------

    if errors:
        status = "Needs Review"

    elif warnings:
        status = "Warnings Found"

    else:
        status = "Valid"

    # -----------------------------------------------------
    # 8. RETURN RESULTS
    # -----------------------------------------------------

    return {
        "status": status,
        "errors": errors,
        "warnings": warnings
    }