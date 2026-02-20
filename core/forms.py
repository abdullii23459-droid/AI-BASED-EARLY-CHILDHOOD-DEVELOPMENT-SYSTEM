from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile, GOVERNANCE_LEVELS
from .location_data import get_mandal_choices


# Andhra Pradesh Mandals (685 total) - Loaded from location_data
AP_MANDALS = get_mandal_choices()

# Andhra Pradesh Districts (28 total - as of Feb 2026)
# Source: https://en.wikipedia.org/wiki/List_of_districts_of_Andhra_Pradesh
AP_DISTRICTS = [
    ('', '--- Select a District ---'),
    # North Andhra (Uttaraandhra) - 6 districts
    ('Alluri Sitharama Raju', 'Alluri Sitharama Raju'),
    ('Anakapalli', 'Anakapalli'),
    ('Parvathipuram Manyam', 'Parvathipuram Manyam'),
    ('Srikakulam', 'Srikakulam'),
    ('Visakhapatnam', 'Visakhapatnam'),
    ('Vizianagaram', 'Vizianagaram'),
    # Coastal Andhra (Kosta Andhra) - 14 districts
    ('Bapatla', 'Bapatla'),
    ('Dr. B. R. Ambedkar Konaseema', 'Dr. B. R. Ambedkar Konaseema'),
    ('East Godavari', 'East Godavari'),
    ('Eluru', 'Eluru'),
    ('Guntur', 'Guntur'),
    ('Kakinada', 'Kakinada'),
    ('Krishna', 'Krishna'),
    ('Markapuram', 'Markapuram'),
    ('NTR', 'NTR'),
    ('Palnadu', 'Palnadu'),
    ('Polavaram', 'Polavaram'),
    ('Prakasam', 'Prakasam'),
    ('Sri Potti Sriramulu Nellore', 'Sri Potti Sriramulu Nellore'),
    ('West Godavari', 'West Godavari'),
    # Rayalaseema - 8 districts
    ('Anantapur', 'Anantapur'),
    ('Annamayya', 'Annamayya'),
    ('Chittoor', 'Chittoor'),
    ('Kurnool', 'Kurnool'),
    ('Nandyal', 'Nandyal'),
    ('Sri Sathya Sai', 'Sri Sathya Sai'),
    ('Tirupati', 'Tirupati'),
    ('YSR Kadapa', 'YSR Kadapa'),
]


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Username",
        widget=forms.TextInput(
            attrs={
                "placeholder": "your_username",
                "autocomplete": "username",
            }
        ),
    )
    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Enter your password",
                "autocomplete": "current-password",
            }
        ),
    )


class RegisterForm(UserCreationForm):
    full_name = forms.CharField(
        label="Full Name",
        max_length=150,
        widget=forms.TextInput(attrs={"placeholder": "Dr. Alex Morgan"}),
    )
    username = forms.CharField(
        label="Username",
        max_length=150,
        widget=forms.TextInput(attrs={"placeholder": "alexmorgan"}),
    )
    email = forms.EmailField(
        label="Work Email",
        widget=forms.EmailInput(attrs={"placeholder": "you@hospital.org"}),
    )
    governance_level = forms.ChoiceField(
        label="Role / Governance Level",
        choices=GOVERNANCE_LEVELS,
        widget=forms.Select(attrs={
            "class": "governance-select",
            "id": "governanceSelect"
        }),
        help_text="Select your role in the ICDS hierarchy",
    )
    anganwadi_centre = forms.CharField(
        label="Anganwadi ID",
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            "placeholder": "e.g., AWW_DEMO_1",
            "class": "location-field",
            "data-role": "aww"
        }),
    )
    sector_name = forms.CharField(
        label="Sector Name",
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            "placeholder": "e.g., Tirupati Sector 3",
            "class": "location-field",
            "data-role": "sector"
        }),
    )
    mandal_name = forms.ChoiceField(
        label="Mandal Name",
        choices=AP_MANDALS,
        required=False,
        widget=forms.Select(attrs={
            "class": "location-field",
            "data-role": "mandal"
        }),
    )
    district_name = forms.ChoiceField(
        label="District Name",
        choices=AP_DISTRICTS,
        required=False,
        widget=forms.Select(attrs={
            "class": "location-field",
            "data-role": "district"
        }),
    )
    state_name = forms.CharField(
        label="State Name",
        max_length=100,
        required=False,
        initial="Andhra Pradesh",
        widget=forms.TextInput(attrs={
            "placeholder": "e.g., Andhra Pradesh",
            "class": "location-field",
            "data-role": "state",
            "value": "Andhra Pradesh"
        }),
    )

    class Meta:
        model = User
        fields = ("full_name", "username", "email", "governance_level", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs.update(
            {"placeholder": "At least 8 characters", "autocomplete": "new-password"}
        )
        self.fields["password2"].widget.attrs.update(
            {"placeholder": "Confirm password", "autocomplete": "new-password"}
        )

    def clean(self):
        cleaned_data = super().clean()
        governance_level = cleaned_data.get("governance_level")
        anganwadi_centre = cleaned_data.get("anganwadi_centre")
        mandal_name = cleaned_data.get("mandal_name")

        if governance_level == "aww" and not anganwadi_centre:
            self.add_error("anganwadi_centre", "Anganwadi ID is required for Anganwadi Worker accounts.")

        if governance_level == "mandal" and not mandal_name:
            self.add_error("mandal_name", "Mandal Name is required for Mandal / CDPO accounts.")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data["full_name"]
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
            
            # Create or update user profile with governance level and location
            profile = user.profile
            mandal_name = self.cleaned_data.get("mandal_name", "")
            if mandal_name and mandal_name.lower().endswith(" mandal"):
                mandal_name = mandal_name[: -len(" mandal")].strip()
            profile.governance_level = self.cleaned_data.get("governance_level", "aww")
            profile.anganwadi_centre = self.cleaned_data.get("anganwadi_centre", "")
            profile.sector_name = self.cleaned_data.get("sector_name", "")
            profile.mandal_name = mandal_name
            profile.district_name = self.cleaned_data.get("district_name", "")
            profile.state_name = self.cleaned_data.get("state_name", "")
            profile.save()
        
        return user
