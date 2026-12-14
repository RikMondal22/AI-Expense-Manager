from langchain.tools import tool
from typing import Literal
import requests
from dotenv import load_dotenv
import os

from db import add_expense, EXPENSE_TYPES

load_dotenv()

CURRENCY_CONVERTER_API_KEY = os.getenv("CURRENCY_CONVERTER_API_KEY")


@tool
def get_conversion_rate(base_currency: str, target_currency: str) -> float:
    """This function fetches the currency conversion factor between a given base currency and a target currency

    Args:
        base_currency: The currency to convert from.
        target_currency: The currency to convert to.
    """
    url = f"https://v6.exchangerate-api.com/v6/{CURRENCY_CONVERTER_API_KEY}/pair/{base_currency}/{target_currency}"

    response = requests.get(url)
    return response.json()


@tool
def convert_currency(base_currency_value: int, conversion_rate: float) -> float:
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
) -> None:
    """This function records the response from the user. and then the record is saved to a database .

    Args:
        amount: The amount of money spent.,
        currency: The currency in which the amount is denominated.,
        expense_type: The type of expense. It can be one of the following: food, health, education, travel, or others.,
        note: A note about the expense.
    """
    try:
        expense_id = add_expense(amount, currency, expense_type, note)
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
