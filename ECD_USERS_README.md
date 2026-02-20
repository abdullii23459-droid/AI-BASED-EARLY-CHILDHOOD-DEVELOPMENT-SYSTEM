# ECD Dashboard - 5 Users & Governance Levels

## Overview
The ECD (Early Childhood Development) Dashboard has been configured with **5 demo users**, each representing a different governance level in the ICDS hierarchy. Each user has a specific role and access level aligned with the Problem Statements C & D requirements.

---

## Dashboard Aggregation Hierarchy

All dashboards support roll-up aggregation at the following levels:

1. **Child Level** → Individual child data
2. **AWC Level** → Anganwadi Centre aggregation
3. **Sector Level** → Multiple AWCs grouped by sector
4. **Mandal Level** → Multiple sectors grouped by mandal
5. **Project Level** → Project-specific aggregation
6. **District Level** → Multiple mandals in a district
7. **State Level** → All districts in the state

---

## Key Features by Governance Level

### Problem Statement C: Decision Support & Performance Monitoring

All users can view:
- **Screening & Coverage:** Total children screened, assessments per centre
- **Risk Stratification:** Children classified by risk levels
- **Referral & Action Support:** Referral lists and completion rates
- **Workforce Performance:** Training records and parent sensitization

### Problem Statement D: Longitudinal Impact Measurement

Senior users (Mandal, District, State) can view:
- **Progress & Trend Tracking:** Improving vs Worsening trends
- **Follow-up Compliance:** Re-assessment and follow-up rates
- **Outcome Monitoring:** Referral outcomes and intervention effectiveness
- **Delay Severity:** Distribution of children by delay count (0-4 delays)

---

## Delay Severity Categories

All dashboards track the following delay severity breakdown:
- **No delays** - Typically developing children
- **1 delay** - Single domain developmental concern
- **2 delays** - Multiple domain involvement
- **3 delays** - Significant developmental concerns
- **4 delays** - Critical developmental delays (all domains affected)

---

## Accessing the Dashboard

1. **Navigate to the Website:** Open the ECD Screening Dashboard application
2. **Select a User:** Use any of the 5 login credentials above
3. **View Role-Specific Dashboard:** The dashboard automatically displays aggregated data based on your governance level

---

## User Profile Information

Each user account includes:
- Full name and email contact
- Governance level classification
- Geographic/administrative assignment (Centre/Sector/Mandal/District/State)
- Automatic UserProfile creation upon first login
- Role-based data access control

---

## Technology Stack

- **User Authentication:** Django built-in authentication
- **User Profiles:** Custom UserProfile model with governance levels
- **Database:** PostgreSQL with child profile, developmental risk, and outcome data
- **Role-Based Access:** Custom permissions system per governance level
- **Template Rendering:** Django templating with governance-level context

---

## Data Privacy & Compliance

- ✅ Role-based access control ensures users only see data they're authorized to access
- ✅ DPDP (Digital Personal Data Protection) compliant
- ✅ Hierarchical access prevents unauthorized data viewing
- ✅ Audit trails available for administrative review

---

## Next Steps

1. **Test Each User:** Log in with each credential to see role-specific dashboards
2. **Verify Data Aggregation:** Confirm data rolls up correctly across governance levels
3. **Configure Data Sources:** Connect to actual ICDS databases for production data
4. **Customize Dashboards:** Modify templates and KPIs per state requirements
5. **Add Additional Users:** Use the `setup_ecd_users` management command as template

---

## Troubleshooting

**Issue:** User can't see dashboard data
- **Solution:** Ensure UserProfile is created (should happen automatically)
- **Check:** `python manage.py shell` and verify `User.profile.governance_level` is set

**Issue:** Wrong data aggregation level
- **Solution:** Verify user's `governance_level` in UserProfile
- **Update:** `UserProfile.objects.filter(user=user_id).update(governance_level='mandal')`

**Issue:** Missing location context
- **Solution:** Update UserProfile with appropriate location fields
- **Fields:** `anganwadi_centre`, `sector_name`, `mandal_name`, `district_name`, `state_name`

---

## Management Commands

Run the setup command again if needed:
```bash
python manage.py setup_ecd_users
```

This will:
- Create all 5 users if they don't exist
- Update existing user profiles with correct governance levels
- Display all login credentials and access levels

---

## Document Reference

This implementation aligns with:
- **Problem Statement C:** Decision Support & Performance Monitoring
- **Problem Statement D:** Longitudinal Impact Measurement
- **ECD Innovation Challenge Dashboard Requirements**
- **ICDS Governance Structure** (AWC → Sector → Mandal → District → State)

