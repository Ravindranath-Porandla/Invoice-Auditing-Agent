from agents.invoice_validation_agent import InvoiceValidationAgent
from agents.business_validation_agent import BusinessValidationAgent

COHERE_API_KEY = "2RsP0VqLm132UCybrmvvtKOwbMUHVcjS8C2CQrY0"

sample_invoice = {
    "invoice_no": "INV-2025-008",
    "invoice_date": "2025-11-01",
    "vendor_id": "SUP-890",
    "currency": "USD",
    "total_amount": 12450.00,
    "line_items": [
        {"item_code": "A001", "description": "SSD Drive", "qty": 10, "unit_price": 120.0, "total": 1200.0}
    ]
}

invoice_agent = InvoiceValidationAgent(
    rules_path="config/invoice_validation_rules.yaml",
    persona_path="config/invoice_agent_persona.yaml",
    cohere_api_key=COHERE_API_KEY
)

business_agent = BusinessValidationAgent(
    rules_path="config/business_validation_rules.yaml",
    persona_path="config/business_agent_persona.yaml",
    cohere_api_key=COHERE_API_KEY
)

print("=== INVOICE DATA VALIDATION ===")
print(invoice_agent.validate(sample_invoice))

print("\n=== BUSINESS VALIDATION ===")
print(business_agent.validate(sample_invoice))
