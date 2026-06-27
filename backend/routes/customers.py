"""
Customer routes — /api/v1/customers/*
"""
from flask import Blueprint, request
from models.customer import CustomerModel, AuditModel
from middleware.auth_middleware import auth_required, get_current_user
from validators.schemas import CreateCustomerSchema, UpdateCustomerSchema, validate_schema
from utils.helpers import success_response, error_response, created_response
from utils.logger import get_logger

logger = get_logger("insurance.routes.customers")
customers_bp = Blueprint("customers", __name__, url_prefix="/api/v1/customers")


@customers_bp.route("", methods=["GET"])
@auth_required
def list_customers():
    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 20))
    search = request.args.get("search", "")
    user = get_current_user()
    agent_id = user["id"] if user.get("role") == "agent" else None
    result = CustomerModel.search(search, page, limit, agent_id=agent_id)
    return success_response(result)


@customers_bp.route("", methods=["POST"])
@auth_required
def create_customer():
    body = request.get_json() or {}
    data, errors = validate_schema(CreateCustomerSchema, body)
    if errors:
        return error_response("Validation failed", 422, errors)

    if CustomerModel.find_by_email(data["email"]):
        return error_response("Customer with this email already exists", 409)

    user = get_current_user()
    data["agent_id"] = user.get("id", "")
    data["agent_name"] = user.get("name", "")
    customer = CustomerModel.create(data)
    AuditModel.log("create", "customer", customer.get("customer_id", ""),
                   user.get("id"), user.get("email"))
    return created_response(customer, "Customer created successfully")


@customers_bp.route("/<customer_id>", methods=["GET"])
@auth_required
def get_customer(customer_id: str):
    customer = CustomerModel.find_by_id(customer_id)
    if not customer:
        return error_response("Customer not found", 404)
    return success_response(customer)


@customers_bp.route("/<customer_id>", methods=["PUT"])
@auth_required
def update_customer(customer_id: str):
    body = request.get_json() or {}
    data, errors = validate_schema(UpdateCustomerSchema, body)
    if errors:
        return error_response("Validation failed", 422, errors)

    if not CustomerModel.find_by_id(customer_id):
        return error_response("Customer not found", 404)

    CustomerModel.update(customer_id, data)
    user = get_current_user()
    AuditModel.log("update", "customer", customer_id, user.get("id"), user.get("email"))
    return success_response(message="Customer updated")


@customers_bp.route("/<customer_id>", methods=["DELETE"])
@auth_required
def delete_customer(customer_id: str):
    if not CustomerModel.soft_delete(customer_id):
        return error_response("Customer not found", 404)
    user = get_current_user()
    AuditModel.log("delete", "customer", customer_id, user.get("id"), user.get("email"))
    return success_response(message="Customer deleted")
