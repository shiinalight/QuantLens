def capm_expected_return(
    risk_free_rate: float,
    beta_value: float,
    market_return: float,
) -> float:
    """
    Capital Asset Pricing Model.

    E(R_i) = R_f + beta_i * (E(R_m) - R_f)
    """

    return (
        risk_free_rate
        + beta_value * (market_return - risk_free_rate)
    )


def calculate_alpha(
    asset_return: float,
    expected_return: float,
) -> float:
    """
    Jensen's Alpha.

    alpha = actual return - expected return
    """

    return asset_return - expected_return
