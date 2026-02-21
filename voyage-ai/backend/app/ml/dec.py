"""
Deep Embedded Clustering: autoencoder + KMeans on latent space. Optional PyTorch.
"""
import numpy as np
import logging
from typing import Tuple, Any

logger = logging.getLogger(__name__)

try:
    import torch
    import torch.nn as nn
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


def fit_dec(X: np.ndarray, n_clusters: int, random_state: int = 42) -> Tuple[Any, np.ndarray]:
    if not TORCH_AVAILABLE:
        from sklearn.cluster import KMeans
        km = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
        labels = km.fit_predict(X)
        return km, labels

    # Simple feedforward autoencoder
    n_features = X.shape[1]
    latent_dim = max(2, min(n_features // 2, 16))
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    class Autoencoder(nn.Module):
        def __init__(self):
            super().__init__()
            self.encoder = nn.Sequential(
                nn.Linear(n_features, 32),
                nn.ReLU(),
                nn.Linear(32, latent_dim),
            )
            self.decoder = nn.Sequential(
                nn.Linear(latent_dim, 32),
                nn.ReLU(),
                nn.Linear(32, n_features),
            )

        def forward(self, x):
            z = self.encoder(x)
            return self.decoder(z), z

    model_ae = Autoencoder().to(device)
    optimizer = torch.optim.Adam(model_ae.parameters(), lr=1e-3)
    X_t = torch.tensor(X, dtype=torch.float32, device=device)
    model_ae.train()
    for _ in range(100):
        optimizer.zero_grad()
        recon, _ = model_ae(X_t)
        loss = nn.functional.mse_loss(recon, X_t)
        loss.backward()
        optimizer.step()

    model_ae.eval()
    with torch.no_grad():
        _, z = model_ae(X_t)
        Z = z.cpu().numpy()

    from sklearn.cluster import KMeans
    km = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
    labels = km.fit_predict(Z)
    # Store both AE and KMeans for later predict: encode then kmeans.predict
    class DECModel:
        def __init__(self, ae, km, device):
            self.ae = ae
            self.km = km
            self.device = device
        def predict(self, X):
            self.ae.eval()
            with torch.no_grad():
                _, z = self.ae(torch.tensor(X, dtype=torch.float32, device=self.device))
                Z = z.cpu().numpy()
            return self.km.predict(Z)
    return DECModel(model_ae, km, device), labels
