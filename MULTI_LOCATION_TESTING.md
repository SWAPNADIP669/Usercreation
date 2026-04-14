# Multi-Location Excel Upload - Testing Examples

## Feature Overview

The Excel upload now supports multiple locations per user in a single cell. The system automatically creates separate database rows for each location.

## Test Cases

### Test Case 1: Single Location (Original Behavior)
**Excel Row:**
```
name: John Doe
user_name: jdoe
upn_id: john.doe@company.com
location: ATL JNPT
```
**Result:** 1 database row created

---

### Test Case 2: Multiple Locations (Comma Separated)
**Excel Row:**
```
name: Jane Smith
user_name: jsmith
upn_id: jane.smith@company.com
location: ATL JNPT, Speedy JNPT, Dadri
```
**Result:** 3 database rows created:
- Jane Smith → ATL JNPT
- Jane Smith → Speedy JNPT
- Jane Smith → Dadri

---

### Test Case 3: Multiple Locations (Semicolon Separated)
**Excel Row:**
```
name: Mike Johnson
user_name: mjohnson
upn_id: mike.johnson@company.com
location: ATL Mundra; Kolkata
```
**Result:** 2 database rows created:
- Mike Johnson → ATL Mundra
- Mike Johnson → Kolkata

---

### Test Case 4: Multiple Locations (Pipe Separated)
**Excel Row:**
```
name: Sarah Williams
user_name: swilliams
upn_id: sarah.williams@company.com
location: Chennai | Speedy Mundra
```
**Result:** 2 database rows created:
- Sarah Williams → Chennai
- Sarah Williams → Speedy Mundra

---

### Test Case 5: Multiple Locations (Slash Separated)
**Excel Row:**
```
name: Robert Brown
user_name: rbrown
upn_id: robert.brown@company.com
location: ATL JNPT / Dadri
```
**Result:** 2 database rows created:
- Robert Brown → ATL JNPT
- Robert Brown → Dadri

---

### Test Case 6: Multiple Locations (Hyphen Separated)
**Excel Row:**
```
name: Emily Davis
user_name: edavis
upn_id: emily.davis@company.com
location: Speedy JNPT - Kolkata - Chennai
```
**Result:** 3 database rows created:
- Emily Davis → Speedy JNPT
- Emily Davis → Kolkata
- Emily Davis → Chennai

---

## Supported Delimiters

| Delimiter | Example | Description |
|-----------|---------|-------------|
| Comma (,) | `ATL JNPT, Dadri` | Most common |
| Semicolon (;) | `ATL JNPT; Dadri` | Alternative separator |
| Pipe (\|) | `ATL JNPT \| Dadri` | Clear visual separator |
| Slash (/) | `ATL JNPT / Dadri` | Forward slash separator |
| Hyphen with spaces ( - ) | `ATL JNPT - Dadri` | Hyphen with surrounding spaces |

**Note:** Hyphens without spaces are kept as part of location names (e.g., "ATL-JNPT" is a single location)

---

## How to Test

1. **Use the provided sample template:**
   - Located at: `sample_users_template.xlsx`
   - Already contains examples with different delimiters

2. **Create your own test file:**
   - Open Excel
   - Create columns: `name`, `user_name`, `upn_id`, `location`
   - Add test data with various delimiters
   - Save as `.xlsx`

3. **Upload and verify:**
   - Open the application
   - Go to "Bulk Upload via Excel" section
   - Select your test file
   - Click "Upload Excel"
   - Check the results message
   - Click "Show Active Users" to verify all rows were created

4. **Expected Results:**
   - Success message shows number of rows created
   - If you uploaded 5 users with 2-3 locations each, you should see 10-15 rows in database
   - Each user-location combination appears as a separate row in the table

---

## Important Notes

- **Duplicate Detection:** Still works per user-location combination
- **Whitespace:** Automatically trimmed from location names
- **Empty Locations:** Rows with no valid locations are skipped with a warning
- **Case Sensitive Columns:** Column names must be exact: `name`, `user_name`, `upn_id`, `location`
- **Case Insensitive Locations:** Location values are automatically normalized (e.g., `dadri` → `Dadri`, `atl jnpt` → `ATL JNPT`)
