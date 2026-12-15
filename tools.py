from langchain.tools import tool,ToolRuntime
from typing import Literal
import requests
from dotenv import load_dotenv
import os
from dataclasses import dataclass
from db import add_expense, EXPENSE_TYPES

load_dotenv()

CURRENCY_CONVERTER_API_KEY = os.getenv("CURRENCY_CONVERTER_API_KEY")

@dataclass
class Context:
    user_id: str 

@tool
def get_conversion_rate(base_currency: str, target_currency: str) -> float:
    """Fetch the conversion rate between a base currency and a target currency.

    Args:
        base_currency: 3-letter code to convert from, e.g. GBP.
        target_currency: 3-letter code to convert to, e.g. INR.
    """
    url = f"https://v6.exchangerate-api.com/v6/{CURRENCY_CONVERTER_API_KEY}/pair/{base_currency}/{target_currency}"

    try:
        data = requests.get(url, timeout=10).json()
    except (requests.RequestException, ValueError):
        # `from None` + fresh message: the original exception text contains the URL (with your key)
        raise RuntimeError("Currency service is unreachable right now.") from None

    if data.get("result") != "success":
        raise ValueError(
            f"Could not get rate {base_currency}->{target_currency}: "
            f"{data.get('error-type', 'unknown error')}"
        )
    return data["conversion_rate"]


@tool
def convert_currency(base_currency_value: float, conversion_rate: float) -> float:
    """Given a currency conversion rate, this function calculates the target currency value from a given base currency value

    Args:
        base_currency_value: The amount of money in the base currency.
        conversion_rate: The conversion rate from the base currency to the target currency.
    """
    return base_currency_value * conversion_rate


@tool
def record_response(
    amount: float,
    currency: str,
    expense_type: Literal["food", "health", "education", "travel", "others"],
    note: str,
    runtime: ToolRuntime[Context]
) -> None:
    """This function records the response from the user. and then the record is saved to a database .

    Args:
        user_id: The id of the user who is recording the expense.,
        amount: The amount of money spent.,
        currency: The currency in which the amount is denominated.,
        expense_type: The type of expense. It can be one of the following: food, health, education, travel, or others.,
        note: A note about the expense.
    """
    try:
        user_id=runtime.context.user_id
        expense_id = add_expense(user_id,amount, currency, expense_type, note)
        return f"Expense recorded with id: {expense_id}"
    except ValueError as e:
        return f"Error recording expense: {e}"


tools = [get_conversion_rate, convert_currency, record_response]


if __name__ == "__main__":
    # print(CURRENCY_CONVERTER_API_KEY)
    print(
        get_conversion_rate.invoke({"base_currency": "USD", "target_currency": "EUR"})
    )
    print(
        convert_currency.invoke({"base_currency_value": 100, "conversion_rate": 0.85})
    )
    print(
        record_response.invoke(
            {
                "amount": 100,
                "currency": "USD",
                "expense_type": "education",
                "note": "Course frr for Machine Learning",
            }
        )
    )
