
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from app.ml.data_loader import load_cmapss_data, compute_rul_labels
from app.ml.features import ACTIVE_SENSORS

# Select dataset
dataset = "FD001"  # Change to FD002 if needed

# Load NASA dataset
raw_train, raw_test, rul_df = load_cmapss_data(dataset=dataset)

# Calculate RUL labels
train_df, test_df = compute_rul_labels(raw_train, raw_test, rul_df)

# Select columns for correlation
if dataset == "FD001":
    cols = ["RUL"] + ACTIVE_SENSORS
else:
    cols = ["RUL"] + [f"sensor_{i}" for i in range(1, 22)]

# Calculate correlation matrix
corr_matrix = train_df[cols].corr()

# Draw heatmap
plt.figure(figsize=(16, 12))

sns.heatmap(
    corr_matrix,
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    vmin=-1,
    vmax=1,
    center=0,
    linewidths=0.5
)

plt.title(f"{dataset} - Sensor Correlation Matrix")
plt.tight_layout()

# Save image
plt.savefig(f"{dataset}_correlation_matrix.png", dpi=300)

# Display image
plt.show()
