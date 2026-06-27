"""
Marshmallow validation schemas for all API inputs.
"""
from marshmallow import Schema, fields, validate, validates, ValidationError, pre_load
from utils.helpers import is_valid_email, is_valid_phone, is_strong_password


# ── Auth Schemas ──────────────────────────────────────────────────────────────

class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=1))


class RegisterSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=2, max=100))
    email = fields.Email(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=8))
    phone = fields.Str(load_default="")
    role = fields.Str(load_default="agent",
                      validate=validate.OneOf(["admin", "manager", "agent", "customer"]))

    @validates("password")
    def validate_password(self, value):
        if not is_strong_password(value):
            raise ValidationError(
                "Password must be at least 8 characters and contain uppercase, "
                "lowercase, digit, and special character."
            )


class ForgotPasswordSchema(Schema):
    email = fields.Email(required=True)


class ResetPasswordSchema(Schema):
    email = fields.Email(required=True)
    otp = fields.Str(required=True, validate=validate.Length(equal=6))
    new_password = fields.Str(required=True, validate=validate.Length(min=8))

    @validates("new_password")
    def validate_password(self, value):
        if not is_strong_password(value):
            raise ValidationError("Password does not meet strength requirements.")


class ChangePasswordSchema(Schema):
    current_password = fields.Str(required=True)
    new_password = fields.Str(required=True, validate=validate.Length(min=8))

    @validates("new_password")
    def validate_password(self, value):
        if not is_strong_password(value):
            raise ValidationError("Password does not meet strength requirements.")


# ── Policy Schemas ────────────────────────────────────────────────────────────

class ProposerSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=2, max=100))
    aadhaar = fields.Str(required=True, validate=validate.Length(equal=12))
    dob = fields.Str(required=True)
    phone = fields.Str(required=True)
    email = fields.Email(required=True)


class InsuredMemberSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=2, max=100))
    aadhaar = fields.Str(required=True, validate=validate.Length(equal=12))
    relation = fields.Str(required=True)
    dob = fields.Str(required=True)


class CreatePolicySchema(Schema):
    company = fields.Str(required=True,
                         validate=validate.OneOf(["ICICI", "NEW_INDIA", "TATA_AIG"]))
    sum_insured = fields.Int(required=True, validate=validate.Range(min=100000))
    start_date = fields.Str(required=True)
    proposer_name = fields.Str(required=True, validate=validate.Length(min=2))
    proposer_aadhaar = fields.Str(required=True, validate=validate.Length(equal=12))
    proposer_dob = fields.Str(required=True)
    proposer_phone = fields.Str(required=True)
    proposer_email = fields.Email(required=True)
    members = fields.List(fields.Dict(), load_default=[])


class RenewPolicySchema(Schema):
    start_date = fields.Str(required=True)


# ── Claim Schemas ─────────────────────────────────────────────────────────────

class CreateClaimSchema(Schema):
    policy_no = fields.Str(required=True)
    claimee_name = fields.Str(required=True, validate=validate.Length(min=2))
    claim_type = fields.Str(required=True, validate=validate.OneOf([
        "hospitalization", "accident", "critical_illness",
        "maternity", "outpatient", "other"
    ]))
    amount = fields.Int(required=True, validate=validate.Range(min=1))
    incident_date = fields.Str(required=True)
    description = fields.Str(load_default="", validate=validate.Length(max=1000))
    hospital_name = fields.Str(load_default="")
    doctor_name = fields.Str(load_default="")


class UpdateClaimStatusSchema(Schema):
    status = fields.Str(required=True, validate=validate.OneOf([
        "submitted", "under_review", "investigation", "approved", "rejected", "paid"
    ]))
    note = fields.Str(load_default="")
    approved_amount = fields.Int(load_default=None, allow_none=True)
    rejection_reason = fields.Str(load_default="")


class AddClaimNoteSchema(Schema):
    note = fields.Str(required=True, validate=validate.Length(min=1, max=1000))


# ── Customer Schemas ──────────────────────────────────────────────────────────

class AddressSchema(Schema):
    street = fields.Str(load_default="")
    city = fields.Str(load_default="")
    state = fields.Str(load_default="")
    pincode = fields.Str(load_default="")
    country = fields.Str(load_default="India")


class NomineeSchema(Schema):
    name = fields.Str(load_default="")
    relation = fields.Str(load_default="")
    age = fields.Int(load_default=None, allow_none=True)
    phone = fields.Str(load_default="")


class CreateCustomerSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=2, max=100))
    email = fields.Email(required=True)
    phone = fields.Str(required=True)
    aadhaar = fields.Str(load_default="")
    dob = fields.Str(load_default="")
    gender = fields.Str(load_default="",
                        validate=validate.OneOf(["male", "female", "other", ""]))
    address = fields.Nested(AddressSchema, load_default={})
    nominee = fields.Nested(NomineeSchema, load_default={})


class UpdateCustomerSchema(Schema):
    name = fields.Str(validate=validate.Length(min=2, max=100))
    phone = fields.Str()
    aadhaar = fields.Str()
    dob = fields.Str()
    gender = fields.Str(validate=validate.OneOf(["male", "female", "other", ""]))
    address = fields.Nested(AddressSchema)
    nominee = fields.Nested(NomineeSchema)
    medical_history = fields.List(fields.Dict())


# ── User Schemas ──────────────────────────────────────────────────────────────

class UpdateUserSchema(Schema):
    name = fields.Str(validate=validate.Length(min=2, max=100))
    phone = fields.Str()
    role = fields.Str(validate=validate.OneOf(["admin", "manager", "agent", "customer"]))
    is_active = fields.Bool()


# ── Quote Schemas ─────────────────────────────────────────────────────────────

class GetQuoteSchema(Schema):
    member_count = fields.Int(required=True, validate=validate.Range(min=1, max=10))
    si = fields.Int(required=True, validate=validate.Range(min=100000))
    dobs = fields.List(fields.Str(), required=True)


# ── Helper function ───────────────────────────────────────────────────────────

def validate_schema(schema_class, data: dict) -> tuple:
    """Validate data against a schema. Returns (cleaned_data, errors)."""
    schema = schema_class()
    errors = schema.validate(data)
    if errors:
        return None, errors
    return schema.load(data), None
