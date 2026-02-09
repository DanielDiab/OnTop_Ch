import pandas as pd
from datetime import timedelta


class PesosRiesgo:
    ISSUE = {
        "payment": 3,
        "technical": 3,
        "onboarding": 2,
        "compliance": 1,
        "benefits": 1,
        "general": 0,
    }
    RECURRENCE = 3
    LONG_OPEN = 2
    CS_SILENCE = 2
    HIGH_VALUE = 3
    UNASSIGNED = 1


def calcular_features(tickets, clients, conversations, history):
    now = tickets["created_at"].max()

    df = tickets.merge(clients, on="client_id", how="left")

    # Días abierto
    df["days_open"] = (now - df["created_at"]).dt.days
    df["long_open"] = (df["status"] != "resolved") & (df["days_open"] >= 7)

    # Recurrencia 30 días
    recent = history[history["created_at"] >= now - timedelta(days=30)]
    rec = (
        recent.groupby(["client_id", "category"])
        .size()
        .reset_index(name="recent_count")
    )

    df = df.merge(rec, on=["client_id", "category"], how="left")
    df["recent_count"] = df["recent_count"].fillna(0)
    df["recurrent"] = df["recent_count"] >= 2

    # Silencio CS
    last_msg = (
        conversations.sort_values("sent_at")
        .groupby("ticket_id")
        .last()
        .reset_index()
    )

    df = df.merge(
        last_msg[["ticket_id", "sender_type", "sent_at"]],
        on="ticket_id",
        how="left",
    )

    df["cs_silence_days"] = (now - df["sent_at"]).dt.days
    df["cs_silence"] = (df["sender_type"] == "customer") & (
        df["cs_silence_days"] >= 5
    )

    # Impacto
    df["issue_weight"] = df["category"].map(PesosRiesgo.ISSUE)
    df["high_value"] = (df["mrr"] >= 2000) | (df["account_tier"] == "enterprise")
    df["unassigned"] = df["assigned_to"].isna()

    return df


def calcular_risk_score(df):
    df["risk_score"] = (
        df["issue_weight"] * 2
        + df["recurrent"].astype(int) * PesosRiesgo.RECURRENCE
        + df["long_open"].astype(int) * PesosRiesgo.LONG_OPEN
        + df["cs_silence"].astype(int) * PesosRiesgo.CS_SILENCE
        + df["high_value"].astype(int) * PesosRiesgo.HIGH_VALUE
        + df["unassigned"].astype(int) * PesosRiesgo.UNASSIGNED
    )

    df["risk_level"] = pd.cut(
        df["risk_score"],
        bins=[-1, 3, 7, 100],
        labels=["low", "medium", "high"],
    )

    return df