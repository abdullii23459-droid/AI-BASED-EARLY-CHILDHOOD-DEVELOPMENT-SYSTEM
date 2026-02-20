# How to Add 679 Andhra Pradesh Mandals

The registration form has been updated to support a dropdown for **Mandal Name** selection. To complete this implementation, you need to provide the complete list of 679 mandals from Andhra Pradesh.

## Format for Mandal List

Provide the mandals in one of the following formats:

### Option 1: Simple List (easiest)
```
Mandal Name 1
Mandal Name 2
Mandal Name 3
...
```

### Option 2: District-wise Organization
```
Anakapalli
- Mandal 1
- Mandal 2

Anantapur
- Mandal 1
- Mandal 2
```

### Option 3: CSV Format
```
mandal_name,district_name
Mandal 1,Anakapalli
Mandal 2,Anakapalli
```

## Action Required

Please provide the complete list of 679 mandals organized by district. Once you provide this, I will:

1. ✅ Add all mandals to `location_data.py`
2. ✅ Make the mandal dropdown functional
3. ✅ Optionally create dependent dropdowns (district → mandals)
4. ✅ Test the registration form

## File Location

The mandal data should be added to:
```
core/location_data.py → MANDALS_BY_DISTRICT dictionary
```

## Example Structure

```python
MANDALS_BY_DISTRICT = {
    'Tirupati': [
        'Tirupati Mandal',
        'Chandragiri Mandal',
        'Satyavedu Mandal',
    ],
    'Chittoor': [
        'Chittoor Mandal',
        'Katpadi Mandal',
        'Palamaner Mandal',
    ],
    # ... (continue for all 26 districts)
}
```

## Next Steps

1. Collect the 679 mandal names organized by district
2. Update `core/location_data.py`
3. Test the registration form to verify dropdown works
4. Optionally add JavaScript for dependent dropdowns

---

**Note:** The form is already configured to accept a dropdown. As soon as you provide the mandal list, the dropdown will be fully functional!
