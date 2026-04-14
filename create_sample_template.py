"""
Script to create a sample Excel template for bulk user upload
"""
import pandas as pd

# Sample data with required columns
# Note: location field can contain multiple locations separated by commas, semicolons, pipes, or slashes
# Location names are case-insensitive and will be automatically normalized
data = {
    'name': ['John Doe', 'Jane Smith', 'Mike Johnson', 'Sarah Williams', 'Robert Brown'],
    'user_name': ['jdoe', 'jsmith', 'mjohnson', 'swilliams', 'rbrown'],
    'upn_id': ['john.doe@company.com', 'jane.smith@company.com', 'mike.johnson@company.com', 'sarah.williams@company.com', 'robert.brown@company.com'],
    'location': ['ATL JNPT', 'Speedy JNPT, Dadri', 'atl mundra; kolkata', 'Chennai | Speedy Mundra', 'DADRI']
}

# Create DataFrame
df = pd.DataFrame(data)

# Save to Excel
output_file = 'sample_users_template.xlsx'
df.to_excel(output_file, index=False, sheet_name='Users')

print(f"Sample Excel template created: {output_file}")
print("\nColumns in the template:")
for col in df.columns:
    print(f"  - {col}")
print("\nIMPORTANT: Column names must match exactly (case-sensitive)")
print("\nNOTE: The 'location' field can contain:")
print("  - Single location: 'ATL JNPT'")
print("  - Multiple locations separated by comma: 'ATL JNPT, Speedy JNPT'")
print("  - Multiple locations separated by semicolon: 'ATL JNPT; Speedy JNPT'")
print("  - Multiple locations separated by pipe: 'ATL JNPT | Speedy JNPT'")
print("  - Multiple locations separated by slash: 'ATL JNPT / Speedy JNPT'")
print("  - Multiple locations separated by hyphen: 'ATL JNPT - Speedy JNPT'")
print("\nNOTE: Location names are case-insensitive:")
print("  - 'dadri', 'Dadri', 'DADRI' all become 'Dadri'")
print("  - 'atl jnpt', 'ATL JNPT', 'Atl Jnpt' all become 'ATL JNPT'")
print("\nEach location will create a separate database row for that user.")
