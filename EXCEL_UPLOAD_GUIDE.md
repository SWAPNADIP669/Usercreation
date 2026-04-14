# Excel Upload Format Guide

## Required Columns (MUST match exactly - case-sensitive)

Your Excel file must contain these 4 columns with exact names:

1. **name** - User's full name
2. **user_name** - Username/login ID
3. **upn_id** - User Principal Name ID (typically email)
4. **location** - Location assignment (can be single or multiple locations)

## Multiple Locations Support

The **location** field now supports multiple locations in a single cell!

### Supported Delimiters

You can separate multiple locations using:
- **Comma**: `ATL JNPT, Speedy JNPT, Dadri`
- **Semicolon**: `ATL JNPT; Speedy JNPT; Dadri`
- **Pipe**: `ATL JNPT | Speedy JNPT | Dadri`
- **Forward slash**: `ATL JNPT / Speedy JNPT / Dadri`
- **Hyphen with spaces**: `ATL JNPT - Speedy JNPT - Dadri`

### How It Works

When you provide multiple locations:
- The system automatically creates **one database row for each location**
- Example: If Excel has `John Doe` with location `ATL JNPT, Dadri`
  - Row 1: John Doe → ATL JNPT
  - Row 2: John Doe → Dadri

## Important Rules

### ✅ DO

- Use exact column names (lowercase, with underscore)
- Include all 4 required columns
- Fill in all fields (no empty cells)
- Use `.xlsx` or `.xls` file format
- You can specify single or multiple locations per user
- Use supported delimiters (comma, semicolon, pipe, slash, or hyphen)
- Location names can be in any case (automatically normalized)

### ❌ DON'T

- Don't add extra columns
- Don't rename columns
- Don't change column case (e.g., "Name" vs "name")
- Don't leave cells empty
- Don't use other file formats (CSV, TXT, etc.)

## Sample Excel File

A sample template file is provided: `sample_users_template.xlsx`

Example data structure:

| name        | user_name | upn_id                    | location                    |
|-------------|-----------|---------------------------|-----------------------------|
| John Doe    | jdoe      | john.doe@company.com      | ATL JNPT                    |
| Jane Smith  | jsmith    | jane.smith@company.com    | Speedy JNPT, Dadri          |
| Mike Johnson| mjohnson  | mike.johnson@company.com  | ATL Mundra; Kolkata         |
| Sarah Williams | swilliams | sarah.williams@company.com | Chennai \| Speedy Mundra   |

**Result:** 
- John Doe: 1 database row (ATL JNPT)
- Jane Smith: 2 database rows (Speedy JNPT, Dadri)  
- Mike Johnson: 2 database rows (ATL Mundra, Kolkata)
- Sarah Williams: 2 database rows (Chennai, Speedy Mundra)
- **Total: 7 rows created from 4 Excel rows**

## Available Locations

- ATL JNPT
- ATL Mundra
- Speedy JNPT
- Speedy Mundra
- Dadri
- Kolkata
- Chennai

**Note:** Location names are **case-insensitive**. The system automatically normalizes them:
- `atl jnpt` → `ATL JNPT`
- `dadri` → `Dadri`
- `SPEEDY MUNDRA` → `Speedy Mundra`
- Any variation will be converted to the standard format

## Upload Process

1. Prepare your Excel file with the exact column names
2. Fill in user data (one row per user-location)
3. Save as .xlsx or .xls
4. In the application, click "Choose Excel File"
5. Select your prepared file
6. Click "Upload Excel"
7. Review the results

## Validation Errors

If your upload fails, you'll receive one of these error messages:

### Column Mismatch
**Error:** "Excel columns must match database fields exactly"
- **Cause:** Column names don't match required fields
- **Solution:** Check column names are exactly: name, user_name, upn_id, location (all lowercase)

### Missing Columns
**Error:** "Missing required columns: [column names]"
- **Cause:** One or more required columns are missing
- **Solution:** Add the missing columns to your Excel file

### Extra Columns
**Error:** "Extra columns found: [column names]"
- **Cause:** Your Excel has additional columns not required
- **Solution:** Remove the extra columns

### Empty Values
**Error:** "Column '[name]' has empty values in rows: [row numbers]"
- **Cause:** One or more cells are empty
- **Solution:** Fill in all required fields

### Invalid File Format
**Error:** "Only Excel files (.xlsx, .xls) are allowed"
- **Cause:** Wrong file format (e.g., CSV, TXT)
- **Solution:** Save your file as .xlsx or .xls format

## Success Response

When upload succeeds, you'll see:
- "Successfully created X user(s)"
- If duplicates exist: "Skipped Y duplicate(s): [user names]"
- The user list will automatically refresh to show new users

## Duplicate Handling

- The system checks for existing active users before inserting
- Duplicates are identified by: name + user_name + upn_id + location
- Duplicate entries are skipped (not inserted again)
- You'll receive a summary of how many were created vs skipped
