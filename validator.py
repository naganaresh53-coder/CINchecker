"""CIN Validator and Component Extraction Engine.

Validates the structural format of a 21-character Indian Corporate Identity
Number (CIN) as defined by the Ministry of Corporate Affairs (MCA).

NOTE: This module performs format validation ONLY. It does not query MCA
databases and cannot confirm whether a company is registered or active.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

# Full 21-character CIN structure pattern:
#   Group 1 (pos 1):      Listing status (L or U)
#   Group 2 (pos 2-6):    5-digit NIC industry code
#   Group 3 (pos 7-8):    2-letter state / ROC jurisdiction code
#   Group 4 (pos 9-12):   4-digit incorporation year
#   Group 5 (pos 13-15):  3-letter company type code
#   Group 6 (pos 16-21):  6-digit ROC registration sequence number
CIN_REGEX = re.compile(
    r"^([LU])(\d{5})([A-Z]{2})(\d{4})([A-Z]{3})(\d{6})$"
)

ALLOWED_CHARS_REGEX = re.compile(r"^[A-Z0-9]+$")

CIN_LENGTH = 21
MIN_INCORPORATION_YEAR = 1850

DISCLAIMER_TEXT = (
    "Format validation only: A valid format confirms that the CIN follows the "
    "expected 21-character MCA structure. It does not verify that the company "
    "is actually registered, active, or authentic with the Ministry of "
    "Corporate Affairs (MCA)."
)

# Position 1: Listing Status
LISTING_STATUS_CODES: dict[str, str] = {
    "L": "Listed Company (listed on a recognized Indian stock exchange)",
    "U": "Unlisted Company",
}

# Positions 7-8: State / Union Territory ROC Jurisdiction Codes
# Includes legacy aliases transitioned by MCA (e.g., OR->OD, TG->TS, UR->UT).
STATE_CODES: dict[str, str] = {
    "AN": "Andaman and Nicobar Islands",
    "AP": "Andhra Pradesh",
    "AR": "Arunachal Pradesh",
    "AS": "Assam",
    "BR": "Bihar",
    "CH": "Chandigarh",
    "CT": "Chhattisgarh",
    "DD": "Daman and Diu",
    "DL": "Delhi",
    "DN": "Dadra and Nagar Haveli",
    "GA": "Goa",
    "GJ": "Gujarat",
    "HP": "Himachal Pradesh",
    "HR": "Haryana",
    "JH": "Jharkhand",
    "JK": "Jammu and Kashmir",
    "KA": "Karnataka",
    "KL": "Kerala",
    "LA": "Ladakh",
    "LD": "Lakshadweep",
    "MH": "Maharashtra",
    "ML": "Meghalaya",
    "MN": "Manipur",
    "MP": "Madhya Pradesh",
    "MZ": "Mizoram",
    "NL": "Nagaland",
    "OD": "Odisha",
    "OR": "Odisha (legacy code, transitioned to OD)",
    "PB": "Punjab",
    "PY": "Puducherry",
    "RJ": "Rajasthan",
    "SK": "Sikkim",
    "TG": "Telangana (legacy code, transitioned to TS)",
    "TN": "Tamil Nadu",
    "TR": "Tripura",
    "TS": "Telangana",
    "UP": "Uttar Pradesh",
    "UR": "Uttarakhand (legacy code, transitioned to UT)",
    "UT": "Uttarakhand",
    "WB": "West Bengal",
}

# Positions 13-15: Company Type / Ownership Classification Codes
COMPANY_TYPE_CODES: dict[str, str] = {
    "PTC": "Private Limited Company",
    "PLC": "Public Limited Company",
    "OPC": "One Person Company",
    "NPL": "Not-for-Profit Company (Section 8)",
    "FTC": "Subsidiary of a Foreign Company",
    "GOI": "Government of India Enterprise",
    "SGC": "State Government Company",
    "ULL": "Public Company with Unlimited Liability",
    "ULT": "Private Company with Unlimited Liability",
    "NDH": "Nidhi Company (Mutual Benefit Society)",
}

# Sample CIN strings solely for demonstrating valid 21-character format structure.
EXAMPLE_CINS: list[dict[str, str]] = [
    {
        "cin": "L01631KA2010PTC096843",
        "label": "Listed · Karnataka · PTC",
        "note": "Format example (21-character structure)",
    },
    {
        "cin": "U72900MH2020PTC123456",
        "label": "Unlisted · Maharashtra · PTC",
        "note": "Format example (21-character structure)",
    },
    {
        "cin": "L17110MH1973PLC019786",
        "label": "Listed · Maharashtra · PLC",
        "note": "Format example (21-character structure)",
    },
    {
        "cin": "U85110DL2021OPC378912",
        "label": "Unlisted · Delhi · OPC",
        "note": "Format example (21-character structure)",
    },
    {
        "cin": "U74999TN2019NPL128456",
        "label": "Unlisted · Tamil Nadu · NPL",
        "note": "Format example (21-character structure)",
    },
]


def normalize_cin(raw_cin: Any) -> str:
    """Trim surrounding whitespace and convert CIN input to uppercase.

    Returns an empty string for ``None``. Raises ``TypeError`` only if the caller
    passes a non-string, non-None value (handled gracefully inside ``validate_cin``).
    """
    if raw_cin is None:
        return ""
    if not isinstance(raw_cin, str):
        raise TypeError("CIN input must be a text string.")
    return raw_cin.strip().upper()


def _build_error(
    field: str,
    position: str,
    value: str,
    message: str,
) -> dict[str, str]:
    """Create a consistent, structured validation error entry."""
    return {
        "field": field,
        "position": position,
        "value": value,
        "message": message,
    }


def _make_segment(
    key: str,
    label: str,
    position: str,
    value: str,
    valid: bool,
    description: str,
) -> dict[str, Any]:
    """Build a single extracted CIN segment record for UI rendering."""
    return {
        "key": key,
        "label": label,
        "position": position,
        "code": value,
        "valid": valid,
        "description": description,
    }


def _validate_components(
    listing_code: str,
    industry_code: str,
    state_code: str,
    year_str: str,
    company_type: str,
    reg_number: str,
    max_year: int,
) -> tuple[list[dict[str, str]], dict[str, dict[str, Any]], list[dict[str, Any]]]:
    """Validate each of the 6 CIN components individually."""
    errors: list[dict[str, str]] = []

    # 1. Listing Status (position 1)
    if listing_code in LISTING_STATUS_CODES:
        listing_valid = True
        listing_desc = LISTING_STATUS_CODES[listing_code]
    else:
        listing_valid = False
        listing_desc = "Invalid listing status code"
        errors.append(
            _build_error(
                field="Listing Status",
                position="1",
                value=listing_code,
                message=(
                    f"Listing status '{listing_code}' is invalid. "
                    "Position 1 must be 'L' (Listed) or 'U' (Unlisted)."
                ),
            )
        )

    # 2. Industry / NIC Code (positions 2-6)
    if not industry_code.isdigit() or len(industry_code) != 5:
        industry_valid = False
        industry_desc = "Must be 5 numeric digits (NIC code)"
        errors.append(
            _build_error(
                field="Industry Code",
                position="2–6",
                value=industry_code,
                message=(
                    f"Industry code '{industry_code}' must contain exactly "
                    "5 numeric digits (National Industrial Classification code)."
                ),
            )
        )
    elif industry_code == "00000":
        industry_valid = False
        industry_desc = "Placeholder code '00000' is not valid"
        errors.append(
            _build_error(
                field="Industry Code",
                position="2–6",
                value=industry_code,
                message=(
                    "Industry code '00000' is not a valid NIC economic "
                    "activity code."
                ),
            )
        )
    else:
        industry_valid = True
        industry_desc = (
            "5-digit NIC (National Industrial Classification) economic activity code"
        )

    # 3. State / ROC Code (positions 7-8)
    if not (state_code.isalpha() and len(state_code) == 2):
        state_valid = False
        state_desc = "Must be 2 uppercase letters"
        errors.append(
            _build_error(
                field="State Code",
                position="7–8",
                value=state_code,
                message=(
                    f"State code '{state_code}' must be a 2-letter alphabetic "
                    "MCA jurisdiction code (e.g., MH, KA, DL, TS)."
                ),
            )
        )
    elif state_code not in STATE_CODES:
        state_valid = False
        state_desc = "Unrecognized MCA state / UT code"
        errors.append(
            _build_error(
                field="State Code",
                position="7–8",
                value=state_code,
                message=(
                    f"State code '{state_code}' is not a recognized Indian "
                    "state or union territory ROC code."
                ),
            )
        )
    else:
        state_valid = True
        state_desc = STATE_CODES[state_code]

    # 4. Incorporation Year (positions 9-12)
    if not year_str.isdigit() or len(year_str) != 4:
        year_valid = False
        year_desc = "Must be a 4-digit year"
        errors.append(
            _build_error(
                field="Incorporation Year",
                position="9–12",
                value=year_str,
                message=(
                    f"Incorporation year '{year_str}' must be a 4-digit number "
                    f"between {MIN_INCORPORATION_YEAR} and {max_year}."
                ),
            )
        )
    else:
        year_int = int(year_str)
        if year_int < MIN_INCORPORATION_YEAR or year_int > max_year:
            year_valid = False
            year_desc = f"Out of allowed range ({MIN_INCORPORATION_YEAR}–{max_year})"
            errors.append(
                _build_error(
                    field="Incorporation Year",
                    position="9–12",
                    value=year_str,
                    message=(
                        f"Incorporation year '{year_str}' is invalid. "
                        f"It must be between {MIN_INCORPORATION_YEAR} and {max_year}."
                    ),
                )
            )
        else:
            year_valid = True
            year_desc = f"Calendar year of incorporation ({year_str})"

    # 5. Company Type Code (positions 13-15)
    if not (company_type.isalpha() and len(company_type) == 3):
        type_valid = False
        type_desc = "Must be 3 uppercase letters"
        errors.append(
            _build_error(
                field="Company Type",
                position="13–15",
                value=company_type,
                message=(
                    f"Company type '{company_type}' must be a 3-letter MCA "
                    "classification code (e.g., PTC, PLC, OPC, NPL)."
                ),
            )
        )
    elif company_type not in COMPANY_TYPE_CODES:
        type_valid = False
        type_desc = "Unrecognized MCA company classification code"
        allowed = ", ".join(sorted(COMPANY_TYPE_CODES))
        errors.append(
            _build_error(
                field="Company Type",
                position="13–15",
                value=company_type,
                message=(
                    f"Company type '{company_type}' is not a recognized MCA "
                    f"code. Supported codes: {allowed}."
                ),
            )
        )
    else:
        type_valid = True
        type_desc = COMPANY_TYPE_CODES[company_type]

    # 6. ROC Registration Number (positions 16-21)
    if not reg_number.isdigit() or len(reg_number) != 6:
        reg_valid = False
        reg_desc = "Must be 6 numeric digits"
        errors.append(
            _build_error(
                field="Registration Number",
                position="16–21",
                value=reg_number,
                message=(
                    f"Registration number '{reg_number}' must contain exactly "
                    "6 numeric digits."
                ),
            )
        )
    elif reg_number == "000000":
        reg_valid = False
        reg_desc = "Sequential number '000000' is not valid"
        errors.append(
            _build_error(
                field="Registration Number",
                position="16–21",
                value=reg_number,
                message=(
                    "Registration number '000000' is invalid. The 6-digit ROC "
                    "sequence number must be greater than 000000."
                ),
            )
        )
    else:
        reg_valid = True
        reg_desc = "6-digit sequential registration number assigned by the ROC"

    segments = [
        _make_segment(
            "listing_status",
            "Listing Status",
            "1",
            listing_code,
            listing_valid,
            listing_desc,
        ),
        _make_segment(
            "industry_code",
            "Industry Code",
            "2–6",
            industry_code,
            industry_valid,
            industry_desc,
        ),
        _make_segment(
            "state_code",
            "State Code",
            "7–8",
            state_code,
            state_valid,
            state_desc,
        ),
        _make_segment(
            "incorporation_year",
            "Incorporation Year",
            "9–12",
            year_str,
            year_valid,
            year_desc,
        ),
        _make_segment(
            "company_type",
            "Company Type",
            "13–15",
            company_type,
            type_valid,
            type_desc,
        ),
        _make_segment(
            "registration_number",
            "Registration Number",
            "16–21",
            reg_number,
            reg_valid,
            reg_desc,
        ),
    ]

    details = {seg["key"]: seg for seg in segments}
    return errors, details, segments


def validate_cin(raw_cin: Any, current_year: int | None = None) -> dict[str, Any]:
    """Validate a CIN string and extract its 6 structural components.

    Args:
        raw_cin: User-provided CIN value.
        current_year: Optional upper bound for incorporation year (useful for
            deterministic unit tests). Defaults to the current calendar year.

    Returns:
        Dictionary containing validation outcome, normalized CIN, extracted
        component details, segment list, field-level errors, and disclaimer.
    """
    max_year = current_year if current_year is not None else datetime.now().year

    try:
        cin = normalize_cin(raw_cin)
    except TypeError:
        return {
            "valid": False,
            "cin": "",
            "status": "invalid_format",
            "format_only": True,
            "message": "Invalid input type. Please provide a CIN as text.",
            "disclaimer": DISCLAIMER_TEXT,
            "errors": [
                _build_error(
                    field="CIN",
                    position="1–21",
                    value=str(raw_cin),
                    message="CIN must be submitted as a string of text.",
                )
            ],
            "details": {},
            "segments": [],
        }

    # 1. Empty input check
    if not cin:
        return {
            "valid": False,
            "cin": "",
            "status": "invalid_format",
            "format_only": True,
            "message": "Please enter a 21-character Corporate Identity Number (CIN).",
            "disclaimer": DISCLAIMER_TEXT,
            "errors": [
                _build_error(
                    field="CIN",
                    position="1–21",
                    value="",
                    message="CIN input cannot be empty.",
                )
            ],
            "details": {},
            "segments": [],
        }

    # 2. Invalid characters check (letters A-Z and digits 0-9 only)
    invalid_chars = sorted({ch for ch in cin if not ("A" <= ch <= "Z" or "0" <= ch <= "9")})
    if invalid_chars:
        display_chars = ", ".join(
            "'space'" if ch.isspace() else f"'{ch}'" for ch in invalid_chars
        )
        return {
            "valid": False,
            "cin": cin,
            "status": "invalid_format",
            "format_only": True,
            "message": (
                f"CIN contains invalid character(s): {display_chars}. "
                "Only letters (A–Z) and digits (0–9) are allowed."
            ),
            "disclaimer": DISCLAIMER_TEXT,
            "errors": [
                _build_error(
                    field="Characters",
                    position="1–21",
                    value=cin,
                    message=(
                        f"Remove invalid character(s): {display_chars}. "
                        "A CIN must contain only uppercase English letters and numbers."
                    ),
                )
            ],
            "details": {},
            "segments": [],
        }

    # 3. Exact 21-character length check
    if len(cin) != CIN_LENGTH:
        diff = CIN_LENGTH - len(cin)
        hint = (
            f"{diff} character(s) too short."
            if diff > 0
            else f"{abs(diff)} character(s) too long."
        )
        return {
            "valid": False,
            "cin": cin,
            "status": "invalid_format",
            "format_only": True,
            "message": (
                f"Invalid length: received {len(cin)} character(s), expected "
                f"exactly {CIN_LENGTH} ({hint})"
            ),
            "disclaimer": DISCLAIMER_TEXT,
            "errors": [
                _build_error(
                    field="Length",
                    position="1–21",
                    value=cin,
                    message=(
                        f"A CIN must be exactly {CIN_LENGTH} characters long. "
                        f"You entered {len(cin)} character(s) — {hint}"
                    ),
                )
            ],
            "details": {},
            "segments": [],
        }

    # 4. Regex structural check + component-by-component extraction and validation
    match = CIN_REGEX.match(cin)
    listing_code = cin[0]
    industry_code = cin[1:6]
    state_code = cin[6:8]
    year_str = cin[8:12]
    company_type = cin[12:15]
    reg_number = cin[15:21]

    errors, details, segments = _validate_components(
        listing_code=listing_code,
        industry_code=industry_code,
        state_code=state_code,
        year_str=year_str,
        company_type=company_type,
        reg_number=reg_number,
        max_year=max_year,
    )

    # Extra safeguard: ensure regex and component checks always agree
    if match is None and not errors:
        errors.append(
            _build_error(
                field="Structure",
                position="1–21",
                value=cin,
                message=(
                    "CIN does not match the required pattern: "
                    "[L|U][5 digits][2 letters][4 digits][3 letters][6 digits]."
                ),
            )
        )

    is_valid = len(errors) == 0
    if is_valid:
        message = (
            f"Valid CIN format! '{cin}' matches the standard 21-character MCA "
            "structure. All 6 components passed format validation."
        )
        status = "valid_format"
    else:
        count = len(errors)
        noun = "issue" if count == 1 else "issues"
        message = (
            f"Invalid CIN format: found {count} validation {noun} in '{cin}'. "
            "Review the highlighted components below."
        )
        status = "invalid_format"

    return {
        "valid": is_valid,
        "cin": cin,
        "status": status,
        "format_only": True,
        "message": message,
        "disclaimer": DISCLAIMER_TEXT,
        "errors": errors,
        "details": details,
        "segments": segments,
    }
