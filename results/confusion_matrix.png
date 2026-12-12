
import os
import matplotlib.pyplot as plt
from sklearn.metrics import (
    confusion_matrix,
    ConfusionMatrixDisplay
)

os.makedirs("results", exist_ok=True)

fig, ax = plt.subplots(1, 2, figsize=(10, 4))

for a, (nama, prediksi) in zip(
    ax,
    [
        ("Gaussian Process", pred_gp),
        ("Nearest Centroid", pred_nc)
    ]
):
    cm = confusion_matrix(y, prediksi, labels=CLASSES)

    ConfusionMatrixDisplay(
        confusion_matrix=cm,
        display_labels=CLASSES
    ).plot(ax=a, colorbar=False)

    a.set_title(nama)

plt.tight_layout()

plt.savefig(
    "results/confusion_matrix.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Confusion matrix berhasil disimpan!")
