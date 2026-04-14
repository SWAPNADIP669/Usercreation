# Location Name Normalization Examples

## Feature Overview

The system now automatically normalizes location names to the standard format, regardless of the case used in the Excel file.

## Standard Location Formats

| Standard Name | All These Variations Work |
|---------------|---------------------------|
| ATL JNPT | `atl jnpt`, `ATL JNPT`, `Atl Jnpt`, `ATL jnpt`, `atl JNPT` |
| ATL Mundra | `atl mundra`, `ATL MUNDRA`, `Atl Mundra`, `ATL mundra` |
| Speedy JNPT | `speedy jnpt`, `SPEEDY JNPT`, `Speedy Jnpt`, `SPEEDY jnpt` |
| Speedy Mundra | `speedy mundra`, `SPEEDY MUNDRA`, `Speedy Mundra` |
| Dadri | `dadri`, `DADRI`, `Dadri`, `DaDrI` |
| Kolkata | `kolkata`, `KOLKATA`, `Kolkata`, `KoLkAtA` |
| Chennai | `chennai`, `CHENNAI`, `Chennai`, `ChEnNaI` |

## Examples

### Example 1: Lowercase Input
**Excel Value:** `atl jnpt, dadri, chennai`
**Normalized To:** `ATL JNPT, Dadri, Chennai`
**Database Rows Created:** 3

### Example 2: Uppercase Input
**Excel Value:** `ATL MUNDRA; SPEEDY JNPT; KOLKATA`
**Normalized To:** `ATL Mundra, Speedy JNPT, Kolkata`
**Database Rows Created:** 3

### Example 3: Mixed Case Input
**Excel Value:** `SpEeDy JnPt | DaDrI`
**Normalized To:** `Speedy JNPT, Dadri`
**Database Rows Created:** 2

### Example 4: Title Case Input
**Excel Value:** `Atl Jnpt / Speedy Mundra`
**Normalized To:** `ATL JNPT, Speedy Mundra`
**Database Rows Created:** 2

### Example 5: Single Location Any Case
**Excel Value:** `DADRI`
**Normalized To:** `Dadri`
**Database Rows Created:** 1

## How It Works

1. **User enters location** in any case: `atl jnpt, DADRI, SpEeDy MuNdRa`
2. **System splits by delimiters** and trims whitespace
3. **Each location is normalized** to the standard format:
   - `atl jnpt` → `ATL JNPT`
   - `DADRI` → `Dadri`
   - `SpEeDy MuNdRa` → `Speedy Mundra`
4. **Database rows created** with standardized names

## Unknown Locations

If a location name is not in the standard list, the system will:
- Convert it to Title Case (first letter of each word capitalized)
- Example: `new location` → `New Location`

This ensures graceful handling of any location names while maintaining consistency.

## Benefits

✅ **User-friendly:** No need to worry about exact capitalization
✅ **Consistent Database:** All location names stored in standard format
✅ **No Duplicates:** `dadri` and `DADRI` are recognized as the same location
✅ **Flexibility:** Works with any combination of cases

## Testing

Try these in your Excel file:
```
name,user_name,upn_id,location
Test User 1,tuser1,test1@company.com,atl jnpt
Test User 2,tuser2,test2@company.com,SPEEDY MUNDRA
Test User 3,tuser3,test3@company.com,DaDrI, ChEnNaI
Test User 4,tuser4,test4@company.com,atl mundra; KOLKATA
```

All will be normalized to the correct standard format automatically!
