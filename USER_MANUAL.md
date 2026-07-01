# User Manual (Estate Ledger)

Welcome to Estate Ledger! This comprehensive guide walks you through using the Smart Rental Management System, segmented by access levels so both Admins and Tenants can maximize their use of the platform.

---

## 1. Getting Started

### Registration & Login

1. Navigate to the homepage or the `/login` route.
2. If you do not have an account, click "Don't have an account? Sign up".
3. **Important**: When signing up, carefully ensure you select your correct role: **Admin** or **Tenant**. Your role dictates the dashboard you see post-login.
4. After signing up, log in with your new email and password.

### Forgot Password

If you forget your password, click "Forgot Password?" on the login page. An email will be dispatched to your registered address containing a secure, time-sensitive reset link.

## 2. Administrator Guide

As an Admin, your interface revolves around high-level administration of your property portfolio.

### 2.1 The Admin Dashboard

Your landing page is the **Performance Metrics** dashboard.

- **KPI Summary**: Instantly view Total Properties, Active Tenants, Occupancy Rate, and tracked Real-Time Revenue.
- **Period Filter**: Use the toggles (Month, Quarter, Year, All Time) to filter the revenue display.
- **Activity Feed**: View the latest timeline of system interactions (New Leases, Maintenance updates, Logged Payments).

### 2.2 Managing Properties

- Click **Properties** in the sidebar.
- Use the **Add Property** button to list a new piece of real-estate to your portfolio. By default, newly added properties are 'Vacant'.
- To modify an existing property, locate it in the list and hit the underlying **Edit** button.

### 2.3 Managing Tenants & Leases

- Click **Tenants** in the sidebar.
- **Onboarding**: When adding a tenant via the dashboard, you must select the property they will occupy. **Note**: You can only select properties that possess a 'Vacant' status.
- Once a tenant is added and linked to a property, that property is automatically marked 'Occupied' to prevent double booking.
- **Offboarding/Eviction**: Deleting a tenant's profile will automatically release their assigned property back to a 'Vacant' status.

### 2.4 Handling Applications

- Click **Applications** in the sidebar.
- Tenants can submit intent to lease directly through their portal. You will see these listed under "Pending".
- Click **Approve** to automatically assign that tenant account to the requested property, or click **Reject** to deny the application.

### 2.5 Logging Financials

- Go to the **Revenue/Financials** tab.
- Whenever a tenant pays their rent, click **Log Payment**, select the tenant from the dropdown, insert the amount, and save. This record immediately influences your Revenue KPI metrics on the dashboard.

### 2.6 Managing Users (Admin Portal)

- Go to the **Users** tab.
- This area displays every registered email in the system.
- _Caution_: Using the **Delete** action here executes a system-wide cleanse. It will delete the user, their specific tenant alias, and subsequently free up their leased property.

---

## 3. Tenant Guide

As a Tenant, your interface is streamlined exclusively to actions involving your immediate living situation.

### 3.1 Applying for a Property

- If an admin has not already assigned you a property, you will load into the **Explore** view upon logging in.
- This page dynamically fetches all 'Vacant' properties within the system.
- Click **Apply** on the listing you desire to submit your application details, preferred move-in date, and terms directly to the building administration.
- Wait for admin approval.

### 3.2 Tenant Dashboard

- Once housed, your dashboard converts to your **Personal Dashboard**, detailing your property address, your precise unit, and brief history.

### 3.3 Payments History

- Go to **Your Payments** to see an itemized transactional receipt list of whenever the administrator logs your rental payments. This serves as your personal ledger and proof of payment.

### 3.4 Maintenance Requests

- Experiencing a leaky sink or broken bulb? Head to the **Maintenance** tab.
- Fill out the straightforward submission ticket describing your grievance. This immediately notifies the administrators. You can check back on this screen to observe if the Admin has updated the status to "Resolved" or "In Progress".

---

## 4. Settings & Account Control

Both roles possess a **Settings** tab. Here, you can:

- **Change Profile Name**: Instantly update the name that displays system-wide.
- **Change Password**: Safely rotate your security credentials using your current underlying password.

_Thank you for utilizing Estate Ledger, simplifying property management day-by-day._
