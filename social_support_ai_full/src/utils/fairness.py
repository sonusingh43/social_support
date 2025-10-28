import numpy as np

def disparate_impact_ratio(y_true, y_pred, sensitive_attr):
    protected_idx = sensitive_attr
    non_prot_idx = ~sensitive_attr
    if protected_idx.sum()==0 or non_prot_idx.sum()==0:
        return None
    p_prot = (y_pred[protected_idx]==1).mean()
    p_non = (y_pred[non_prot_idx]==1).mean()
    if p_non==0:
        return None
    return float(p_prot / p_non)

def equal_opportunity_gap(y_true, y_pred, sensitive_attr):
    protected_idx = sensitive_attr
    non_prot_idx = ~sensitive_attr
    def tpr(y_true, y_pred, idx):
        mask = idx & (y_true==1)
        if mask.sum()==0:
            return None
        return float((y_pred[mask]==1).mean())
    t_prot = tpr(y_true, y_pred, protected_idx)
    t_non = tpr(y_true, y_pred, non_prot_idx)
    if t_prot is None or t_non is None:
        return None
    return t_prot - t_non
