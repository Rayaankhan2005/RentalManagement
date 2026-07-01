# Product Requirements Document (PRD) 
**Project Name:** Estate Ledger (Smart Rental Management System)

## 1. Introduction
Estate Ledger is a comprehensive, web-based property and tenant management system. It aims to bridge the gap between property administrators/landlords and their tenants by providing a centralized dashboard for managing leases, collecting payments, tracking property occupancy, and handling maintenance issues efficiently.

## 2. Target Audience
1. **Property Administrators / Landlords**: Individuals or small-to-medium businesses that manage multiple rental properties and need an organized way to track tenants, revenues, and tasks.
2. **Tenants (Residents)**: Renters looking for a transparent system to submit lease applications, track their rental payments, and report maintenance issues.

## 3. Core Roles & Permissions
- **Admin**: Has full access to the system. Can manage properties, onboard and manage tenants, oversee user accounts, review applications, log financial transactions, and update maintenance requests.
- **Tenant**: Has restricted access. Can apply for vacant properties, view their lease profile, monitor their personal payment history, and submit maintenance tickets.

## 4. Key Features & Requirements

### 4.1 Authentication & User Management
* **Registration**: Users can register an account specifying whether they are an Admin or a Tenant.
* **Onboarding Emails**: Automated welcome emails sent asynchronously after successful registration using SMTP.
* **Forgot & Reset Password**: Secure token-based password reset workflow with email verification.
* **User Management Portal**: Admins have a dedicated view to see all registered users. Admins can permanently delete user accounts which safely cascades to remove associated leased data and resets property statuses to vacant.

### 4.2 Property Management
* **Property Portfolio Display**: Real-time overview of total properties, units, and occupancy rates.
* **CRUD Properties**: Add, edit, or delete property listings. Fields include address, unit count, expected monthly income, and property type.
* **Dynamic Property States**: Properties hold dynamic statuses mapping closely to their occupancy (e.g., Vacant vs. Occupied).

### 4.3 Tenant & Lease Management
* **Tenant Directory**: An index of all active and past tenants showcasing their lease terms and rent amounts.
* **Lease Assignments**: Linking a registered user/tenant to a property automatically adjusts the property state to 'Occupied'.
* **Lease Termination**: Deleting or removing a tenant releases the linked property state back to 'Vacant'.

### 4.4 Financials & Revenue Tracking
* **Dashboard Analytics**: High-level financial tracking based on filtered period times (month, quarter, year, all-time).
* **Payment Logging**: Admins can log manual or automatic rent payments against a specific tenant's ledger.
* **Transaction History**: Centralized feed for viewing all payments. 

### 4.5 Maintenance & Operations
* **Tenant Reporting**: Tenants can log into their portal to submit new maintenance requests, specifying the issue description.
* **Admin Triaging**: Admins view a global maintenance queue and update the status of issues (e.g., Open, In Progress, Resolved).

### 4.6 Tenant Application Workflow
* **Discovery (Explore)**: Unassigned tenants can browse currently 'Vacant' properties.
* **Application Submission**: Tenants can submit a lease application including their desired move-in date and terms.
* **Application Processing**: Admins can review pending applications to either Reject or Approve. Approving an application automatically links the tenant, updates the property status, and adjusts expected rents.

## 5. Technical Specifications
- **Backend Framework**: Python with Flask.
- **Database**: SQLite (managed via local `rental.db`).
- **Frontend Template Engine**: Jinja2 logic integrated with standard HTML5.
- **Styling**: Tailwind CSS (Utility-first CSS) utilizing a customized theme config defining premium typography (Manrope & Inter) and a harmonious color palette.
- **Session Management**: Native Flask server-side session handling.

## 6. Future Capabilities (V2 Roadmap)
- Integration with third-party digital payment gateways (e.g., Stripe, PayPal).
- Automated AI-driven tenant background screening.
- Mobile application ports using frameworks like React Native or Flutter.
