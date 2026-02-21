import numpy as np

def price_fee(prob_late, base_fee=0.01, risk_markup=0.04, fee_cap=0.06):
    fee = base_fee + risk_markup * prob_late
    return np.clip(fee, 0.0, fee_cap)