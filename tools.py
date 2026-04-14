"""
tools.py — Mock database and tool functions for Bookly Support Agent

Think of this file as a pretend backend. In a real product, these functions
would make API calls to a real database, order management system, and auth service.
Here we use hardcoded fake data (called "mocks") — this is 100% standard practice
when prototyping and explicitly allowed in the assignment.

Design note: Keeping tools in a separate file keeps agent.py clean and makes it
easy to swap in real implementations later. This is a good production pattern.
"""

import json
from datetime import datetime

# ─────────────────────────────────────────────
# MOCK DATABASE
# ─────────────────────────────────────────────
# These are fake orders. In production this would be a database query.
# We use order IDs like "BK-1001" to look realistic.

MOCK_ORDERS = {
    "BK-1001": {
        "status": "Delivered",
        "item": "The Midnight Library by Matt Haig",
        "order_date": "April 1, 2026",
        "delivery_date": "April 7, 2026",
        "tracking_number": "USPS-78239410",
        "customer_email": "jane@example.com",
        "price": "$14.99",
    },
    "BK-1002": {
        "status": "Shipped",
        "item": "Atomic Habits by James Clear",
        "order_date": "April 5, 2026",
        "estimated_delivery": "April 12, 2026",
        "tracking_number": "FEDEX-45210981",
        "customer_email": "jane@example.com",
        "price": "$18.00",
    },
    "BK-1003": {
        "status": "Processing",
        "item": "Dune by Frank Herbert",
        "order_date": "April 9, 2026",
        "estimated_ship_date": "April 11, 2026",
        "tracking_number": None,  # Not shipped yet
        "customer_email": "bob@example.com",
        "price": "$12.50",
    },
    "BK-1004": {
        "status": "Delivered",
        "item": "1984 by George Orwell",
        "order_date": "March 20, 2026",
        "delivery_date": "March 26, 2026",
        "tracking_number": "UPS-93847120",
        "customer_email": "alice@example.com",
        "price": "$9.99",
    },
    # Personal addition — good demo order for the return flow.
    # The "arrived with a torn cover" scenario makes for a clean walkthrough.
    "BK-1005": {
        "status": "Delivered",
        "item": "The Psychology of Money by Morgan Housel",
        "order_date": "April 3, 2026",
        "delivery_date": "April 9, 2026",
        "tracking_number": "USPS-55102938",
        "customer_email": "bala@example.com",
        "price": "$16.99",
    },
}

# Bookly policy text. In production these would be fetched from a CMS or knowledge base.
POLICIES = {
    "returns": (
        "Bookly accepts returns within 30 days of delivery. "
        "Items must be in original condition. To start a return, "
        "have your order ID ready and contact support. "
        "You'll receive a prepaid return label by email within 24 hours. "
        "Refunds are processed within 5-7 business days of receiving the returned item."
    ),
    "shipping": (
        "Standard shipping takes 5-7 business days and is free on orders over $25. "
        "Expedited shipping (2-3 days) is available for $8.99. "
        "Express overnight shipping is available for $19.99. "
        "Orders are processed within 1-2 business days of placement."
    ),
    "password": (
        "To reset your Bookly password, visit bookly.com/reset-password "
        "and enter your email address. You'll receive a reset link valid for 15 minutes. "
        "If you don't see the email, check your spam folder. "
        "For account lockouts, please contact support with your registered email."
    ),
    "cancellation": (
        "Orders can be cancelled within 1 hour of placement if they haven't entered processing. "
        "Once an order is in 'Processing' or later status, it cannot be cancelled. "
        "If your order has shipped, you'll need to return it after delivery."
    ),
}


# ─────────────────────────────────────────────
# TOOL FUNCTIONS
# These are the functions the AI agent can "call" during a conversation.
# Each function returns a dict that gets passed back to the agent.
# ─────────────────────────────────────────────

def get_order_status(order_id: str) -> dict:
    """
    Look up an order by ID. Returns order details or a not-found message.

    Why this tool exists: The agent should NEVER guess or make up order info.
    By forcing it to call this function, we guarantee all order data is real
    (or in this case, realistically mocked).
    """
    # Normalize: handle lowercase input like "bk-1001"
    order = MOCK_ORDERS.get(order_id.upper())

    if order:
        return {
            "found": True,
            "order_id": order_id.upper(),
            **order  # Unpack all order fields into the response
        }
    else:
        return {
            "found": False,
            "message": (
                f"No order found with ID '{order_id}'. "
                "Please double-check the order ID from your confirmation email."
            )
        }


def submit_return_request(order_id: str, reason: str) -> dict:
    """
    Submit a return request for a delivered order.

    Design note: We validate business logic here (e.g., can only return delivered orders).
    The agent receives the validation result and communicates it to the user.
    This prevents the agent from ever claiming a return was submitted when it wasn't.
    """
    order = MOCK_ORDERS.get(order_id.upper())

    if not order:
        return {
            "success": False,
            "message": f"Order '{order_id}' not found. Cannot process return."
        }

    if order["status"] != "Delivered":
        return {
            "success": False,
            "message": (
                f"Cannot process return — your order status is '{order['status']}'. "
                "Returns can only be initiated for delivered orders. "
                "Once your order is delivered, you'll have 30 days to return it."
            )
        }

    # Generate a mock return ID
    return_id = f"RET-{order_id.upper()}-{datetime.now().strftime('%Y%m%d')}"

    return {
        "success": True,
        "return_id": return_id,
        "item": order["item"],
        "customer_email": order["customer_email"],
        "message": (
            f"Return request submitted successfully! "
            f"Return ID: {return_id}. "
            f"A prepaid shipping label will be sent to {order['customer_email']} within 24 hours. "
            "Refunds are processed within 5-7 business days of receiving your return."
        )
    }


def get_policy(topic: str) -> dict:
    """
    Retrieve Bookly policy information on a given topic.

    Design note: Instead of baking policy text into the system prompt (which inflates
    token cost on every call), we retrieve it on demand. This is more scalable.
    In production, this would query a knowledge base or vector store.
    """
    topic_lower = topic.lower()

    # Try to find a matching policy (fuzzy keyword match)
    for key, policy_text in POLICIES.items():
        if key in topic_lower or topic_lower in key:
            return {
                "found": True,
                "topic": key,
                "policy": policy_text
            }

    # If no exact match, return the most relevant ones
    return {
        "found": False,
        "available_topics": list(POLICIES.keys()),
        "message": (
            f"I don't have specific policy information on '{topic}'. "
            f"I can help with: {', '.join(POLICIES.keys())}."
        )
    }


def reset_password(email: str) -> dict:
    """
    Trigger a password reset email for a customer.

    Design note: In production this would call an auth service API.
    We always return success here (even for unknown emails) — this is intentional
    security design. Telling users "that email isn't registered" leaks account info.
    """
    # Basic email format validation
    if "@" not in email or "." not in email.split("@")[-1]:
        return {
            "success": False,
            "message": "That doesn't look like a valid email address. Please double-check."
        }

    return {
        "success": True,
        "message": (
            f"A password reset link has been sent to {email} (if an account exists). "
            "The link expires in 15 minutes. "
            "If you don't see the email within a few minutes, please check your spam folder."
        )
    }


# ─────────────────────────────────────────────
# TOOL ROUTER
# A single function that maps tool names to implementations.
# The agent.py file calls this instead of importing each function individually.
# ─────────────────────────────────────────────

def execute_tool(tool_name: str, tool_input: dict) -> str:
    """
    Route a tool call from the agent to the right function.
    Returns a JSON string (required format for the Anthropic API tool result).
    """
    tool_map = {
        "get_order_status": get_order_status,
        "submit_return_request": submit_return_request,
        "get_policy": get_policy,
        "reset_password": reset_password,
    }

    if tool_name not in tool_map:
        result = {"error": f"Unknown tool: {tool_name}"}
    else:
        try:
            result = tool_map[tool_name](**tool_input)
        except TypeError as e:
            result = {"error": f"Tool called with wrong arguments: {str(e)}"}

    return json.dumps(result)
