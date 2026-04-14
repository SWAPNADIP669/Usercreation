# User Management System with Multi-Location Support

This application allows you to create users with multiple location assignments. When a user is created with multiple locations, the system automatically creates separate database entries for each location.

## Features

- ✅ Create users with Name, User Name, UPN ID, and multiple Locations
- ✅ Select one or more locations using checkboxes
- ✅ Automatic creation of multiple database rows (one per location)
- ✅ **NEW: Bulk upload users via Excel file with field validation**
- ✅ View users in a scrollable table with frozen headers
- ✅ Deactivate (soft delete) specific user-location entries
- ✅ Track both active and inactive users
- ✅ Direct connection to Redshift database
- ✅ Modern, responsive UI
- ✅ Real-time feedback with toast notifications
- ✅ Smart user counting (users with multiple locations counted as 1 unique user)

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- Access to the Redshift database (credentials already configured)

### Installation

1. **Navigate to the backend directory:**
   ```powershell
   cd backend
   ```

2. **Install Python dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

### Running the Application

1. **Start the backend server:**
   ```powershell
   cd backend
   python main.py
   ```

   The server will start on `http://localhost:8000`

2. **Open the application:**
   - Open your web browser
   - Navigate to: `http://localhost:8000`

### How It Works

#### Manual User Creation

1. **Select Multiple Locations:**
   - Open the application in your browser
   - Fill in the user's Name and UPN ID
   - Check one or more location checkboxes
   - The UI will show how many locations are selected

2. **Create User:**
   - Click the "Create User" button
   - The system will create **one database row for each selected location**
   - For example, if you select "ATL JNPT" and "ATL Mundra":
     - Row 1: Name, UPN ID, "ATL JNPT"
     - Row 2: Name, UPN ID, "ATL Mundra"

#### Bulk Upload via Excel

1. **Prepare Your Excel File:**
   - The Excel file must have **exactly** these columns (case-sensitive):
     - `name` - User's full name
     - `user_name` - Username
     - `upn_id` - User Principal Name ID
     - `location` - Location assignment (can be single or multiple locations)
   - **IMPORTANT:** Column names must match exactly (case-sensitive)
   - **NEW: Multiple Locations Support**
     - You can now specify multiple locations in a single cell
     - Use delimiters: comma (,), semicolon (;), pipe (|), slash (/), or hyphen with spaces ( - )
     - Example: `ATL JNPT, Speedy JNPT, Dadri` creates 3 separate database rows
     - Location names are case-insensitive and automatically normalized (e.g., `dadri` → `Dadri`)
   - No additional or missing columns are allowed
   - A sample template file (`sample_users_template.xlsx`) is provided in the project root

2. **Upload the Excel File:**
   - In the "Create New User" card, scroll to the "Bulk Upload via Excel" section
   - Click "Choose Excel File" and select your prepared Excel file
   - Only `.xlsx` and `.xls` files are accepted
   - Click "Upload Excel" button

3. **Field Validation:**
   - The system validates that Excel columns match database fields **exactly**
   - If columns don't match, you'll receive a detailed error message showing:
     - Required columns
     - Found columns
     - Missing columns (if any)
     - Extra columns (if any)
   - Empty values in required columns are not allowed

4. **Upload Results:**
   - Successfully created users will be reported with count
   - Duplicate users (already exist in database) will be skipped
   - A summary message shows how many users were created and skipped

#### View Users

3. **View Users:**
   - Click "Show Active Users" to see all created users in a scrollable table
   - Each location assignment appears as a separate row in the table
   - The dashboard displays two counts:
     - **Active Users**: Unique users currently active (based on unique name)
     - **Inactive Users**: Unique users that have been deactivated
   - Use the "Deactivate" button to soft-delete specific user-location entries (marks as inactive)

### Database Configuration

The application is pre-configured to connect to:
- **Host:** mdm-prod-redshift-cluster.cfqxizigixlg.ap-south-1.redshift.amazonaws.com
- **Port:** 5439
- **Database:** prod_gati_warehouse
- **User:** bireports_team
- **Schema:** spotfire_reports_dev
- **Table:** predictionreportuser_mst

The application uses the existing table `spotfire_reports_dev.predictionreportuser_mst`.

### Table Schema

The application expects the following columns in the existing table:
```sql
-- Existing table: spotfire_reports_dev.predictionreportuser_mst
-- Required columns:
--   name VARCHAR - User's full name
--   user_name VARCHAR - Username
--   upn_id VARCHAR - User Principal Name ID
--   location VARCHAR - Location assignment

-- The application will automatically add this column if it doesn't exist:
--   is_active BOOLEAN DEFAULT TRUE - Active status for soft deletes
```

### API Endpoints

- `GET /` - Serves the HTML interface
- `POST /api/create-user` - Creates user entries for all selected locations
- `GET /api/users` - Retrieves all active users
- `GET /api/health` - Health check endpoint

### Example Usage

**Creating a user with 2 locations:**

Input:
- Name: John Doe
- User Name: johndoe
- UPN ID: john.doe@company.com
- Locations: ☑️ ATL JNPT, ☑️ Speedy Mundra

Result in database:
| name     | user_name | upn_id                | location      |
|----------|-----------|---------------------- |---------------|
| John Doe | johndoe   | john.doe@company.com  | ATL JNPT      |
| John Doe | johndoe   | john.doe@company.com  | Speedy Mundra |

**Note:** Even though this creates 2 database entries, the **Active Users** count will show **1** unique user (based on unique names). When you deactivate a user, they will move to the **Inactive Users** count.

### Troubleshooting

**Error: "Failed to create user. Please check if the backend is running."**
- Ensure the backend server is running (`python main.py` in the backend directory)
- Check that port 8000 is not being used by another application

**Database Connection Issues:**
- Verify network connectivity to the Redshift cluster
- Check that the database credentials are correct
- Ensure your IP is whitelisted in the Redshift security group

**No locations appearing:**
- Make sure you select at least one location checkbox before clicking "Create User"
- The selected count should show "X locations selected"

**How Deactivation Works:**
- When you click "Deactivate", the user entry is marked as inactive (soft delete)
- The `is_active` column is automatically added to your table if it doesn't exist
- Inactive users are hidden from the table but still counted in the "Inactive Users" stat

### Available Locations

- ATL JNPT
- ATL Mundra
- Speedy JNPT
- Speedy Mundra
- Dadri
- Kolkata
- Chennai

## Security Notes

⚠️ **Important:** The database credentials are currently hardcoded in the application. For production use, consider:
- Moving credentials to environment variables
- Using AWS Secrets Manager
- Implementing proper authentication and authorization
- Using HTTPS in production
