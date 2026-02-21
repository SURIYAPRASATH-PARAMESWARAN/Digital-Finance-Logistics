def instant_pay_decision(prob_late, threshold=0.4):
    return (prob_late < threshold).astype(int)