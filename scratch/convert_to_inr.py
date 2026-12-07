import glob
import re

replacements = [
    ("($ USD)", "(₹ INR)"),
    ("($USD)", "(₹ INR)"),
    ("$ USD", "₹ INR"),
    ("($)", "(₹)"),
    ("Min $", "Min ₹"),
    ("Max $", "Max ₹"),
    ("Rate: $", "Rate: ₹"),
    ("$400 - $700", "₹25,000 - ₹50,000"),
    ("Order Now ($", "Order Now (₹"),
    ("Secure $", "Secure ₹"),
    ("Client Budget: $", "Client Budget: ₹"),
    ("for $", "for ₹"),
    ("default:\"50\"", "default:\"1500\""),
    ("placeholder=\"Max Price ($)\"", "placeholder=\"Max Price (₹)\""),
    ("placeholder=\"Min $\"", "placeholder=\"Min ₹\""),
    ("placeholder=\"Max $\"", "placeholder=\"Max ₹\""),
    ("Hourly Rate ($ USD)", "Hourly Rate (₹ INR)"),
    ("Budget ($ USD)", "Budget (₹ INR)"),
    ("Budget Range ($ USD)", "Budget Range (₹ INR)"),
    ("Proposed Bid ($ USD)", "Proposed Bid (₹ INR)"),
    ("Fixed Price ($ USD)", "Fixed Price (₹ INR)"),
    ("Your Total Bid ($ USD)", "Your Total Bid (₹ INR)"),
]

# 1. Update templates
files = glob.glob("templates/**/*.html", recursive=True)
modified = 0
for f in files:
    with open(f, "r", encoding="utf-8") as fh:
        original = fh.read()
    content = original

    # Replace specific text patterns
    for old, new in replacements:
        content = content.replace(old, new)

    # In templates, replace '${{' with '₹{{'
    content = content.replace("${{", "₹{{")
    content = content.replace("+${{", "+₹{{")
    content = content.replace(">${", ">₹{")
    
    # In home.html JavaScript
    content = content.replace(
        "`$${data.min_budget} - $${data.max_budget} (Recommended: $${data.recommended_budget})`",
        "`₹${data.min_budget.toLocaleString()} - ₹${data.max_budget.toLocaleString()} (Recommended: ₹${data.recommended_budget.toLocaleString()})`"
    )
    content = content.replace(
        "document.getElementById('resBudget').textContent = `$${data.min_budget}",
        "document.getElementById('resBudget').textContent = `₹${data.min_budget}"
    )

    # Replace any lone '$' in html elements like ">$" with ">₹"
    content = re.sub(r'>\s*\$(\d)', r'>₹\1', content)

    if content != original:
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(content)
        modified += 1
        print(f"Updated Template: {f}")

print(f"Total templates updated to INR (₹): {modified}")
