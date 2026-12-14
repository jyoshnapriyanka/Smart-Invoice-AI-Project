
# SmartInvoiceAI 📄

SmartInvoiceAI is an AI-powered invoice processing application built using Python, Streamlit, and Google Gemini AI.

It automatically extracts important information from uploaded invoice documents and converts unstructured invoice data into structured information.

## 🚀 Features

- Upload invoice documents in PDF and image formats.
- AI-powered invoice data extraction using Google Gemini AI.
- Extract vendor and invoice details.
- Extract invoice number and invoice date.
- Extract line items and descriptions.
- Extract quantity, unit price, and amount.
- Calculate and display invoice totals.
- Validate extracted invoice information.
- Review extracted invoice details.
- Store invoice records.
- Dashboard for invoice analysis.
- Export invoice information.

## 🛠️ Technologies Used

- Python
- Streamlit
- Google Gemini AI
- Pandas
- SQLite
- PyMuPDF
- Pillow

## 📂 Project Structure

```text
SmartInvoiceAI/
│
├── app.py
├── ai_extractor.py
├── validator.py
├── database.py
├── requirements.txt
├── .env
│
├── data/
│   └── smartinvoice.db
│
└── assets/
```

## ⚙️ Installation

### Step 1: Clone Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd SmartInvoiceAI
```

### Step 2: Create Virtual Environment

```bash
python -m venv .venv
```

### Step 3: Activate Virtual Environment

Windows:

```bash
.venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure API Key

Create a `.env` file in the project folder.

Add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Never upload your actual API key to GitHub.

## ▶️ Run the Application

Execute the following command:

```bash
python -m streamlit run app.py
```

Open the application in your browser:

```text
http://localhost:8501
```

## 📋 How It Works

1. Upload an invoice PDF or image.
2. Gemini AI analyzes the uploaded document.
3. Extracts invoice information.
4. Identifies line items, quantities, and prices.
5. Displays extracted invoice details.
6. Validates the extracted information.
7. Review and save invoice information.
8. View invoice records in the dashboard.

## 📊 Extracted Invoice Information

- Vendor Name
- Invoice Number
- Invoice Date
- Due Date
- Description
- Quantity
- Unit Price
- Amount
- Subtotal
- Tax
- Total Amount

## 💾 Database

SQLite is used to store invoice information and maintain invoice records.

## 🔮 Future Enhancements

- Improve invoice extraction accuracy.
- Support multiple invoice formats.
- Add advanced invoice analytics.
- Add multilingual invoice processing.
- Improve invoice validation.

## 👩‍💻 Project Name

**SmartInvoiceAI – AI-Powered Invoice Extraction System**

## 📝 Conclusion

SmartInvoiceAI simplifies invoice processing by using Artificial Intelligence to extract, organize, and validate invoice information automatically.

It reduces manual data entry and makes invoice management easier and faster.

---

**Developed using Python, Streamlit, and Google Gemini AI.**
