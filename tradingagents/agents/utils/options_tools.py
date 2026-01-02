"""Options data tools for LangChain agents."""

from langchain_core.tools import tool
from typing import Annotated
from tradingagents.dataflows.interface import route_to_vendor


@tool
def get_options_chain(
    symbol: Annotated[str, "ticker symbol of the company"],
    expiration_date: Annotated[str, "expiration date YYYY-MM-DD or 'nearest'"] = "nearest",
) -> str:
    """
    Retrieve options chain data (calls and puts) for a given ticker.
    Includes strike prices, bid/ask, volume, open interest, and implied volatility.

    Args:
        symbol: Ticker symbol of the company, e.g. AAPL, TSLA
        expiration_date: Specific expiration date or 'nearest' for closest expiration

    Returns:
        Formatted options chain data with calls and puts
    """
    return route_to_vendor("get_options_chain", symbol, expiration_date)


@tool
def get_implied_volatility(
    symbol: Annotated[str, "ticker symbol of the company"],
    option_type: Annotated[str, "'call' or 'put'"] = "call",
    strike_range: Annotated[float, "percentage range around current price (0.1 = 10%)"] = 0.1,
) -> str:
    """
    Get implied volatility surface for options analysis.
    Useful for understanding market expectations of future volatility.

    Args:
        symbol: Ticker symbol of the company
        option_type: 'call' or 'put'
        strike_range: Percentage range around current price to include (default 10%)

    Returns:
        Implied volatility data for options near the money
    """
    return route_to_vendor("get_implied_volatility", symbol, option_type, strike_range)


@tool
def get_options_greeks(
    symbol: Annotated[str, "ticker symbol of the company"],
    option_type: Annotated[str, "'call' or 'put'"],
    strike: Annotated[float, "strike price"],
    expiration: Annotated[str, "expiration date YYYY-MM-DD"],
) -> str:
    """
    Calculate options Greeks: delta, gamma, theta, vega, rho.
    Essential for options risk management and strategy selection.

    Args:
        symbol: Ticker symbol of the company
        option_type: 'call' or 'put'
        strike: Strike price of the option
        expiration: Expiration date of the option

    Returns:
        Options Greeks with explanations
    """
    return route_to_vendor("get_options_greeks", symbol, option_type, strike, expiration)


@tool
def get_put_call_ratio(
    symbol: Annotated[str, "ticker symbol of the company"],
) -> str:
    """
    Get put/call ratio as a sentiment indicator.
    High ratio suggests bearish sentiment, low ratio suggests bullish sentiment.

    Args:
        symbol: Ticker symbol of the company

    Returns:
        Put/call ratio analysis with interpretation
    """
    return route_to_vendor("get_put_call_ratio", symbol)


@tool
def get_options_volume(
    symbol: Annotated[str, "ticker symbol of the company"],
    expiration_date: Annotated[str, "expiration date YYYY-MM-DD or 'nearest'"] = "nearest",
) -> str:
    """
    Get options volume and open interest data to identify unusual activity.
    High volume relative to open interest may indicate smart money movements.

    Args:
        symbol: Ticker symbol of the company
        expiration_date: Specific expiration or 'nearest'

    Returns:
        Volume analysis with top contracts and unusual activity
    """
    return route_to_vendor("get_options_volume", symbol, expiration_date)
