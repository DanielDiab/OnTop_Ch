import argparse
import pandas as pd
from scoring import calcular_features, calcular_risk_score


def main(data_dir, out_dir):
    tickets = pd.read_csv(f"{data_dir}/tickets.csv", parse_dates=["created_at", "resolved_at"])
    clients = pd.read_csv(f"{data_dir}/clients.csv", parse_dates=["signup_date"])
    conversations = pd.read_csv(f"{data_dir}/conversations.csv", parse_dates=["sent_at"])
    history = pd.read_csv(
    f"{data_dir}/ticket_history.csv",
    parse_dates=["created_at"]
)

    df = calcular_features(tickets, clients, conversations, history)
    df = calcular_risk_score(df)

    prioritized = (
        df[df["status"] != "resolved"]
        .sort_values("risk_score", ascending=False)
    )

    prioritized.to_csv(f"{out_dir}/cs_prioritized_tickets.csv", index=False)
    df.to_csv(f"{out_dir}/tickets_scored_all.csv", index=False)

    print("Listo, Outputs generados en", out_dir)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", default="data")
    parser.add_argument("--out_dir", default="outputs")
    args = parser.parse_args()

    main(args.data_dir, args.out_dir)