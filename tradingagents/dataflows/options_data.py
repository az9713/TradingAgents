"""Options data vendor implementation using yfinance."""

from typing import Annotated
from datetime import datetime
import yfinance as yf
import numpy as np


def get_options_chain(
    ticker: Annotated[str, "ticker symbol of the company"],
    expiration_date: Annotated[str, "expiration date YYYY-MM-DD or 'nearest'"] = "nearest",
) -> str:
    """
    Get options chain data (calls and puts) for a ticker.

    Args:
        ticker: Stock ticker symbol
        expiration_date: Specific expiration date or 'nearest' for closest expiration

    Returns:
        Formatted string with options chain data
    """
    try:
        ticker_obj = yf.Ticker(ticker.upper())

        # Get available expiration dates
        expirations = ticker_obj.options
        if not expirations:
            return f"No options data available for {ticker}"

        # Select expiration date
        if expiration_date.lower() == "nearest":
            selected_exp = expirations[0]
        else:
            if expiration_date in expirations:
                selected_exp = expiration_date
            else:
                # Find closest expiration
                target = datetime.strptime(expiration_date, "%Y-%m-%d")
                closest = min(expirations, key=lambda x: abs(datetime.strptime(x, "%Y-%m-%d") - target))
                selected_exp = closest

        # Get options chain
        opt_chain = ticker_obj.option_chain(selected_exp)
        calls = opt_chain.calls
        puts = opt_chain.puts

        # Get current stock price for context
        info = ticker_obj.info
        current_price = info.get('currentPrice', info.get('regularMarketPrice', 'N/A'))

        # Format output
        header = f"# Options Chain for {ticker.upper()}\n"
        header += f"# Expiration: {selected_exp}\n"
        header += f"# Current Stock Price: ${current_price}\n"
        header += f"# Available Expirations: {', '.join(expirations[:5])}{'...' if len(expirations) > 5 else ''}\n"
        header += f"# Retrieved: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        # Calls summary
        calls_summary = "## CALLS\n"
        calls_summary += f"Total Contracts: {len(calls)}\n"
        if not calls.empty:
            # Select key columns
            cols = ['strike', 'lastPrice', 'bid', 'ask', 'volume', 'openInterest', 'impliedVolatility']
            available_cols = [c for c in cols if c in calls.columns]
            calls_data = calls[available_cols].head(20)
            calls_summary += calls_data.to_string(index=False) + "\n"

        # Puts summary
        puts_summary = "\n## PUTS\n"
        puts_summary += f"Total Contracts: {len(puts)}\n"
        if not puts.empty:
            cols = ['strike', 'lastPrice', 'bid', 'ask', 'volume', 'openInterest', 'impliedVolatility']
            available_cols = [c for c in cols if c in puts.columns]
            puts_data = puts[available_cols].head(20)
            puts_summary += puts_data.to_string(index=False) + "\n"

        return header + calls_summary + puts_summary

    except Exception as e:
        return f"Error retrieving options chain for {ticker}: {str(e)}"


def get_implied_volatility(
    ticker: Annotated[str, "ticker symbol of the company"],
    option_type: Annotated[str, "'call' or 'put'"] = "call",
    strike_range: Annotated[float, "percentage range around current price (0.1 = 10%)"] = 0.1,
) -> str:
    """
    Get implied volatility for options near the money.

    Args:
        ticker: Stock ticker symbol
        option_type: 'call' or 'put'
        strike_range: Percentage range around current price to include

    Returns:
        Formatted string with IV data
    """
    try:
        ticker_obj = yf.Ticker(ticker.upper())

        # Get current price
        info = ticker_obj.info
        current_price = info.get('currentPrice', info.get('regularMarketPrice', None))
        if current_price is None:
            return f"Could not get current price for {ticker}"

        # Get available expirations
        expirations = ticker_obj.options
        if not expirations:
            return f"No options data available for {ticker}"

        # Calculate strike range
        lower_bound = current_price * (1 - strike_range)
        upper_bound = current_price * (1 + strike_range)

        header = f"# Implied Volatility Analysis for {ticker.upper()}\n"
        header += f"# Current Price: ${current_price:.2f}\n"
        header += f"# Strike Range: ${lower_bound:.2f} - ${upper_bound:.2f}\n"
        header += f"# Option Type: {option_type.upper()}\n\n"

        iv_data = []

        # Get IV for first 3 expirations
        for exp in expirations[:3]:
            try:
                opt_chain = ticker_obj.option_chain(exp)
                data = opt_chain.calls if option_type.lower() == 'call' else opt_chain.puts

                # Filter by strike range
                mask = (data['strike'] >= lower_bound) & (data['strike'] <= upper_bound)
                filtered = data[mask]

                if not filtered.empty:
                    avg_iv = filtered['impliedVolatility'].mean()
                    iv_data.append(f"Expiration {exp}: Avg IV = {avg_iv:.2%}, Contracts = {len(filtered)}")

                    # Add individual strikes
                    for _, row in filtered.iterrows():
                        iv_data.append(f"  Strike ${row['strike']:.2f}: IV = {row['impliedVolatility']:.2%}")

            except Exception as e:
                iv_data.append(f"Expiration {exp}: Error - {str(e)}")

        return header + "\n".join(iv_data)

    except Exception as e:
        return f"Error retrieving IV data for {ticker}: {str(e)}"


def get_options_greeks(
    ticker: Annotated[str, "ticker symbol of the company"],
    option_type: Annotated[str, "'call' or 'put'"],
    strike: Annotated[float, "strike price"],
    expiration: Annotated[str, "expiration date YYYY-MM-DD"],
) -> str:
    """
    Get options Greeks for a specific contract.
    Note: yfinance doesn't provide Greeks directly, so we estimate them.

    Args:
        ticker: Stock ticker symbol
        option_type: 'call' or 'put'
        strike: Strike price
        expiration: Expiration date

    Returns:
        Formatted string with Greeks estimates
    """
    try:
        ticker_obj = yf.Ticker(ticker.upper())

        # Get current price and options data
        info = ticker_obj.info
        current_price = info.get('currentPrice', info.get('regularMarketPrice', None))

        expirations = ticker_obj.options
        if expiration not in expirations:
            return f"Expiration {expiration} not available. Available: {', '.join(expirations[:5])}"

        opt_chain = ticker_obj.option_chain(expiration)
        data = opt_chain.calls if option_type.lower() == 'call' else opt_chain.puts

        # Find the specific contract
        contract = data[data['strike'] == strike]
        if contract.empty:
            # Find nearest strike
            nearest_strike = data.iloc[(data['strike'] - strike).abs().argsort()[:1]]['strike'].values[0]
            contract = data[data['strike'] == nearest_strike]
            strike = nearest_strike

        if contract.empty:
            return f"No contract found for {ticker} {option_type} at strike ${strike}"

        row = contract.iloc[0]
        iv = row.get('impliedVolatility', 0.3)

        # Calculate days to expiration
        exp_date = datetime.strptime(expiration, "%Y-%m-%d")
        days_to_exp = (exp_date - datetime.now()).days
        time_to_exp = max(days_to_exp / 365.0, 0.001)  # In years

        # Simple Black-Scholes Greeks approximation
        from math import log, sqrt, exp
        from scipy.stats import norm

        S = current_price
        K = strike
        r = 0.05  # Risk-free rate assumption
        sigma = iv
        T = time_to_exp

        d1 = (log(S/K) + (r + sigma**2/2)*T) / (sigma*sqrt(T))
        d2 = d1 - sigma*sqrt(T)

        if option_type.lower() == 'call':
            delta = norm.cdf(d1)
            theta = (-(S*norm.pdf(d1)*sigma)/(2*sqrt(T)) - r*K*exp(-r*T)*norm.cdf(d2)) / 365
        else:
            delta = norm.cdf(d1) - 1
            theta = (-(S*norm.pdf(d1)*sigma)/(2*sqrt(T)) + r*K*exp(-r*T)*norm.cdf(-d2)) / 365

        gamma = norm.pdf(d1) / (S * sigma * sqrt(T))
        vega = S * norm.pdf(d1) * sqrt(T) / 100
        rho = K * T * exp(-r*T) * (norm.cdf(d2) if option_type.lower() == 'call' else -norm.cdf(-d2)) / 100

        header = f"# Options Greeks for {ticker.upper()} {option_type.upper()}\n"
        header += f"# Strike: ${strike:.2f} | Expiration: {expiration}\n"
        header += f"# Current Price: ${current_price:.2f}\n"
        header += f"# Days to Expiration: {days_to_exp}\n"
        header += f"# Implied Volatility: {iv:.2%}\n\n"

        greeks = f"## GREEKS (Estimated)\n"
        greeks += f"Delta: {delta:.4f} (Position sensitivity to $1 price change)\n"
        greeks += f"Gamma: {gamma:.6f} (Rate of delta change)\n"
        greeks += f"Theta: ${theta:.4f} (Daily time decay)\n"
        greeks += f"Vega: ${vega:.4f} (Sensitivity to 1% IV change)\n"
        greeks += f"Rho: ${rho:.4f} (Sensitivity to 1% rate change)\n"

        contract_info = f"\n## CONTRACT INFO\n"
        contract_info += f"Last Price: ${row.get('lastPrice', 'N/A')}\n"
        contract_info += f"Bid: ${row.get('bid', 'N/A')} | Ask: ${row.get('ask', 'N/A')}\n"
        contract_info += f"Volume: {row.get('volume', 'N/A')} | Open Interest: {row.get('openInterest', 'N/A')}\n"

        return header + greeks + contract_info

    except ImportError:
        return f"Greeks calculation requires scipy. Install with: pip install scipy"
    except Exception as e:
        return f"Error calculating Greeks for {ticker}: {str(e)}"


def get_put_call_ratio(
    ticker: Annotated[str, "ticker symbol of the company"],
) -> str:
    """
    Get put/call ratio as a sentiment indicator.

    Args:
        ticker: Stock ticker symbol

    Returns:
        Formatted string with put/call ratio analysis
    """
    try:
        ticker_obj = yf.Ticker(ticker.upper())

        expirations = ticker_obj.options
        if not expirations:
            return f"No options data available for {ticker}"

        # Get current price for context
        info = ticker_obj.info
        current_price = info.get('currentPrice', info.get('regularMarketPrice', 'N/A'))

        header = f"# Put/Call Ratio Analysis for {ticker.upper()}\n"
        header += f"# Current Price: ${current_price}\n"
        header += f"# Retrieved: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        results = []
        total_call_volume = 0
        total_put_volume = 0
        total_call_oi = 0
        total_put_oi = 0

        # Analyze first 4 expirations
        for exp in expirations[:4]:
            try:
                opt_chain = ticker_obj.option_chain(exp)

                call_volume = opt_chain.calls['volume'].sum()
                put_volume = opt_chain.puts['volume'].sum()
                call_oi = opt_chain.calls['openInterest'].sum()
                put_oi = opt_chain.puts['openInterest'].sum()

                # Handle NaN values
                call_volume = 0 if np.isnan(call_volume) else call_volume
                put_volume = 0 if np.isnan(put_volume) else put_volume
                call_oi = 0 if np.isnan(call_oi) else call_oi
                put_oi = 0 if np.isnan(put_oi) else put_oi

                total_call_volume += call_volume
                total_put_volume += put_volume
                total_call_oi += call_oi
                total_put_oi += put_oi

                volume_ratio = put_volume / call_volume if call_volume > 0 else float('inf')
                oi_ratio = put_oi / call_oi if call_oi > 0 else float('inf')

                results.append(f"## Expiration: {exp}")
                results.append(f"Call Volume: {int(call_volume):,} | Put Volume: {int(put_volume):,}")
                results.append(f"Call OI: {int(call_oi):,} | Put OI: {int(put_oi):,}")
                results.append(f"Volume P/C Ratio: {volume_ratio:.2f}")
                results.append(f"OI P/C Ratio: {oi_ratio:.2f}")
                results.append("")

            except Exception as e:
                results.append(f"## Expiration: {exp} - Error: {str(e)}\n")

        # Overall summary
        overall_volume_ratio = total_put_volume / total_call_volume if total_call_volume > 0 else float('inf')
        overall_oi_ratio = total_put_oi / total_call_oi if total_call_oi > 0 else float('inf')

        summary = "## OVERALL SUMMARY\n"
        summary += f"Total Call Volume: {int(total_call_volume):,}\n"
        summary += f"Total Put Volume: {int(total_put_volume):,}\n"
        summary += f"Overall Volume P/C Ratio: {overall_volume_ratio:.2f}\n"
        summary += f"Overall OI P/C Ratio: {overall_oi_ratio:.2f}\n\n"

        # Interpretation
        interpretation = "## INTERPRETATION\n"
        if overall_volume_ratio > 1.0:
            interpretation += f"P/C Ratio of {overall_volume_ratio:.2f} > 1.0 suggests BEARISH sentiment\n"
            interpretation += "(More puts being traded than calls)\n"
        elif overall_volume_ratio < 0.7:
            interpretation += f"P/C Ratio of {overall_volume_ratio:.2f} < 0.7 suggests BULLISH sentiment\n"
            interpretation += "(More calls being traded than puts)\n"
        else:
            interpretation += f"P/C Ratio of {overall_volume_ratio:.2f} is NEUTRAL\n"
            interpretation += "(Balanced options activity)\n"

        return header + summary + "\n".join(results) + "\n" + interpretation

    except Exception as e:
        return f"Error calculating put/call ratio for {ticker}: {str(e)}"


def get_options_volume(
    ticker: Annotated[str, "ticker symbol of the company"],
    expiration_date: Annotated[str, "expiration date YYYY-MM-DD or 'nearest'"] = "nearest",
) -> str:
    """
    Get options volume and open interest data.

    Args:
        ticker: Stock ticker symbol
        expiration_date: Specific expiration or 'nearest'

    Returns:
        Formatted string with volume analysis
    """
    try:
        ticker_obj = yf.Ticker(ticker.upper())

        expirations = ticker_obj.options
        if not expirations:
            return f"No options data available for {ticker}"

        # Select expiration
        if expiration_date.lower() == "nearest":
            selected_exp = expirations[0]
        elif expiration_date in expirations:
            selected_exp = expiration_date
        else:
            return f"Expiration {expiration_date} not available. Available: {', '.join(expirations[:5])}"

        opt_chain = ticker_obj.option_chain(selected_exp)

        # Get current price
        info = ticker_obj.info
        current_price = info.get('currentPrice', info.get('regularMarketPrice', 0))

        header = f"# Options Volume Analysis for {ticker.upper()}\n"
        header += f"# Expiration: {selected_exp}\n"
        header += f"# Current Price: ${current_price}\n"
        header += f"# Retrieved: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

        # Top calls by volume
        calls = opt_chain.calls.copy()
        calls['type'] = 'CALL'
        calls_sorted = calls.nlargest(10, 'volume')

        # Top puts by volume
        puts = opt_chain.puts.copy()
        puts['type'] = 'PUT'
        puts_sorted = puts.nlargest(10, 'volume')

        calls_section = "## TOP 10 CALLS BY VOLUME\n"
        for _, row in calls_sorted.iterrows():
            volume = int(row['volume']) if not np.isnan(row['volume']) else 0
            oi = int(row['openInterest']) if not np.isnan(row['openInterest']) else 0
            calls_section += f"Strike ${row['strike']:.2f}: Vol={volume:,}, OI={oi:,}, IV={row['impliedVolatility']:.2%}\n"

        puts_section = "\n## TOP 10 PUTS BY VOLUME\n"
        for _, row in puts_sorted.iterrows():
            volume = int(row['volume']) if not np.isnan(row['volume']) else 0
            oi = int(row['openInterest']) if not np.isnan(row['openInterest']) else 0
            puts_section += f"Strike ${row['strike']:.2f}: Vol={volume:,}, OI={oi:,}, IV={row['impliedVolatility']:.2%}\n"

        # Unusual activity (high volume relative to OI)
        unusual_section = "\n## UNUSUAL ACTIVITY (Volume > 2x Open Interest)\n"
        all_options = pd.concat([calls, puts])
        all_options['vol_oi_ratio'] = all_options['volume'] / all_options['openInterest'].replace(0, 1)
        unusual = all_options[all_options['vol_oi_ratio'] > 2].nlargest(5, 'volume')

        if not unusual.empty:
            for _, row in unusual.iterrows():
                volume = int(row['volume']) if not np.isnan(row['volume']) else 0
                oi = int(row['openInterest']) if not np.isnan(row['openInterest']) else 0
                unusual_section += f"{row['type']} ${row['strike']:.2f}: Vol={volume:,}, OI={oi:,}, Ratio={row['vol_oi_ratio']:.1f}x\n"
        else:
            unusual_section += "No unusual activity detected\n"

        return header + calls_section + puts_section + unusual_section

    except Exception as e:
        return f"Error retrieving options volume for {ticker}: {str(e)}"


# Import pandas for the get_options_volume function
import pandas as pd
